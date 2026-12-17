// RePaper S08j. Run from repository root with Node.js >=18. No dependencies.
import {readFileSync,writeFileSync,mkdirSync} from "node:fs";
import {gunzipSync} from "node:zlib";
import {createHash} from "node:crypto";
import {join} from "node:path";

function rotate(a,k) {
  return a.slice(k).concat(a.slice(0,k));
}

function boundary(row,mode) {
  if (mode === "head") return row.slice(0,4);
  if (mode === "tail") return row.slice(-4);
  return row.slice(-4).concat(row.slice(0,4));
}

function propose(row,others,mode="main") {
  if (!["main","free","head","tail"].includes(mode) || others.length<3)
    throw Error("Input");
  const refs=others.map(r=>boundary(r,mode));
  const candidates=row.map((_,k)=>{
    const x=boundary(rotate(row,k),mode);
    const distances=refs.map(y=>x.reduce((s,v,j)=>s+Math.min(8,Math.abs(v-y[j])),0));
    distances.sort((a,b)=>a-b);
    return {k,loss:(distances[0]+distances[1]+distances[2])/(3*x.length)};
  });
  const base=candidates[0].loss;
  candidates.sort((a,b)=>a.loss-b.loss||a.k-b.k);
  const [best,second]=candidates;
  const gain=base-best.loss,margin=second.loss-best.loss;
  const accept=margin>0 && (mode==="free" || (gain>=1-1e-10 && margin>=.25-1e-10));
  return {shift:accept?best.k:0,best:best.k,base,loss:best.loss,gain,margin,ranking:candidates};
}

function predict(input,mode="main") {
  if (!input.every(r=>r.length>=8 && r.every(x=>Number.isFinite(x)&&x>0)))
    throw Error("Expected physical strip widths");
  return input.map((row,i)=>propose(row,input.filter((_,j)=>i!==j),mode));
}

function joint(row,others) {
  function window(a,k) {
    return [-2,-1,0,1].map(j=>a[(k+j+a.length)%a.length]);
  }
  const ends=others.map(a=>window(a,0));
  const inside=others.flatMap(a=>Array.from({length:a.length-3},(_,j)=>window(a,j+2)));
  function density(x,ref) {
    let v=0;
    for(const y of ref){
      let d=0;
      for(let j=0;j<4;j++) d+=(x[j]-y[j])**2;
      v+=Math.exp(-d/4.5);
    }
    return v/ref.length+.001;
  }
  const candidates=row.map((_,k)=>{
    const x=window(row,k);
    return {k,ratio:density(x,ends)/density(x,inside)};
  });
  const base=candidates[0].ratio;
  candidates.sort((a,b)=>b.ratio-a.ratio||a.k-b.k);
  const [best,second]=candidates;
  const gain=best.ratio/base, margin=best.ratio/second.ratio;
  const accept=best.ratio>=3 && gain>=3 && margin>=2;
  return {shift:accept?best.k:0,best:best.k,base,ratio:best.ratio,gain,margin};
}

function occupancy(rows,records) {
  const input=rows.map(r=>Array(r.geometry.length).fill(0));
  const map=new Map(rows.map((r,i)=>[r.group+"/"+r.doc,i]));
  for (const line of records.trim().split(/\r?\n/).slice(1)) {
    const [g,d,p,,b]=line.split(",",5);
    const v=input[map.get(g+"/"+d)];
    if(!v || !Number.isInteger(+p)||+p<1||+p>v.length||!/^[0-6]$/.test(b)||v[p-1]&(1<<b))
      throw Error("Bad measurement");
    v[p-1]|=1<<b;
  }
  return input;
}
function sparse(row,loose=false){
  const n=row.map(v=>v.toString(2).split("1").length-1);
  const c=n.map((v,k)=>({k,sum:v+n.at(k-1)}));
  const base=c[0].sum;
  c.sort((a,b)=>a.sum-b.sum||a.k-b.k);
  const [best,second]=c;
  const gain=base-best.sum,margin=second.sum-best.sum;
  const accept=margin>0 && (loose || (best.sum<=4 && gain>=5 && margin>=2));
  return {shift:accept?best.k:0,best:best.k,base,min:best.sum,gain,margin};
}

function assess(data,decisions) {
  function count(o){return o.slice(1).filter((x,j)=>x===o[j]+1).length;}
  return data.map(({group,doc,order:o},i)=>{
    const {shift}=decisions[i],n=o.length;
    const before=count(o),after=count(rotate(o,shift));
    const ok=before===n-1,fixed=after===n-1;
    const cyclic=!ok && count(rotate(o,o.indexOf(1)))===n-1;
    return {group,doc,n,before,after,ok,cyclic,shift,fixed};
  });
}
function totals(rows) {
  const num=f=>rows.filter(f).length;
  return {pages:rows.length,changed:num(a=>a.shift!==0),before:num(a=>a.ok),after:num(a=>a.fixed),
    eligible:num(a=>a.cyclic),recovered:num(a=>a.fixed&&!a.ok),lost:num(a=>a.ok&&!a.fixed),
    links_before:rows.reduce((s,a)=>s+a.before,0),links_after:rows.reduce((s,a)=>s+a.after,0)};
}

function csv(body){
  const [header,...lines]=body.trim().split(/\r?\n/);
  const fields=header.split(",");
  return lines.map(line=>{
    const row=line.split(",");
    if(row.length!==fields.length) throw Error("CSV field count");
    return Object.fromEntries(fields.map((f,i)=>[f,row[i]]));
  });
}

function dump(rows) {
  const keys=Object.keys(rows[0]);
  return [keys.join(","),...rows.map(row=>keys.map(k=>{
    const v=row[k];
    if(v===undefined || /[,\n"]/.test(String(v))) throw Error(k);
    return typeof v==="number" ? +v.toFixed(6) : v;
  }).join(","))].join("\n")+"\n";
}

function originalChecks(data,pages,entries,bandText) {
  // Existing coordinates are in the common reference at H=825. Strip height
  // is constant across observations of a strip. Existing links keep S08i's labels.
  const heights=new Map();
  for(const s of csv(bandText)){
    const id=s.group+"/"+s.doc+"/"+s.pos;
    if(heights.has(id)&&heights.get(id)!==+s.strip_h) throw Error("Height");
    heights.set(id,+s.strip_h);
  }
  let offset=0;
  const checks=data.map(({group,doc,order,geometry},i)=>{
    const pg=pages[i],n=order.length;
    const a=entries.slice(offset,offset+n);offset+=n;
    if(pg.group!==group||pg.doc!==doc||+pg.strips!==n||a.length!==n||
       a.some((r,j)=>r.group!==group||r.doc!==doc||+r.position!==j+1||+r.strip!==order[j]))
      throw Error("Unpaired evaluation");
    const dx=(j,k)=>+a[k].x_ref- +a[j].x_ref;
    const known=j=>a[j].x_ref!=="";
    const h=j=>heights.get(group+"/"+doc+"/"+(j+1));
    function classify(j,k){
      if(!known(j)||!known(k))return "unknown";
      const expected=(geometry[j].width+geometry[k].width)*pg.step_y*7/(h(j)+h(k));
      if(!(expected>0))throw Error("Missing geometry");
      const ratio=dx(j,k)/expected;
      return ratio>=.55&&ratio<=1.45?"consistent":"conflict";
    }
    for(let j=0;j<n-1;j++){
      if(classify(j,j+1)!==a[j].next_image)throw Error("Stale edge classification");
    }
    function check(shift){
      const ids=rotate(a.map((_,j)=>j),shift), identified=ids.filter(known);
      let inversion=false;
      for(let j=1;j<identified.length;j++)
        if(identified.slice(0,j).some(k=>dx(k,identified[j])< -9))inversion=true;
      const edges=ids.slice(1).map((id,j)=>classify(ids[j],id));
      const image=inversion||edges.includes("conflict")?"conflict":
                  edges.includes("unknown")?"partial":"consistent";
      return {image,added:shift?classify(n-1,0):"none",
              removed:shift?classify(shift-1,shift):"none",
              inversions:Number(inversion),
              ref_good:edges.filter(s=>s==="consistent").length,
              ref_bad:edges.filter(s=>s==="conflict").length,
              ref_open:edges.filter(s=>s==="unknown").length};
    }
    if(pg.image!==check(0).image) throw Error("Baseline image status");
    return check;
  });
  if(offset!==entries.length)throw Error("Unused strips");
  return checks;
}

function predictions(rows,bands) {
  // The primary decision sees only widths of the strips in the unaltered
  // order returned by S08i. Preserve D2 and D3 as disjoint batches.
  const out={base:rows.map(()=>({shift:0}))};
  const widths=rows.map(r=>r.geometry.map(g=>g.width));
  if(rows.length!==120||rows.some((r,i)=>r.group!==(i<20?"D2":"D3")))
    throw Error("Source groups");
  for(const mode of ["main","free","head","tail","joint"]) {
    out[mode]=[widths.slice(0,20),widths.slice(20)].flatMap(a=>
      mode==="joint"?a.map((row,i)=>joint(row,a.filter((_,k)=>i!==k))):predict(a,mode));
  }
  const obs=occupancy(rows,bands);
  out.sparse=obs.map(r=>sparse(r));
  out.loose=obs.map(r=>sparse(r,true));
  return out;
}

function replay(rows,bands,pages,entries){
  const projected=rows.map(({group,doc,geometry})=>({group,doc,geometry:geometry.map(({width})=>({width}))}));
  const pred=predictions(projected,bands);
  if(!rows.every(({order,geometry})=>order.length===geometry.length &&
      order.slice().sort((a,b)=>a-b).every((v,k)=>v===k+1)))throw Error("Order");
  const checks=originalChecks(rows,csv(pages),csv(entries),bands);
  const detail=[],report=[],changes=[];
  for(const [mode,decisions] of Object.entries(pred)){
    const states=assess(rows,decisions).map((s,i)=>{
      const p=decisions[i],check=checks[i](p.shift);
      const old=checks[i](0).image;
      const row={mode,...s,best:p.best??0,base_score:p.base??"",candidate:p.loss??p.ratio??p.min??"",
                 advantage:p.gain??"",margin:p.margin??"",previous:old,...check};
      if(s.shift)changes.push(row);
      detail.push(row);return row;
    });
    for(const group of ["D2","D3","all"]){
      const subset=states.filter(r=>group==="all"||group===r.group);
      const extra={};
      for(const field of ["ref_good","ref_bad","ref_open"])
        extra[field]=subset.reduce((a,r)=>a+r[field],0);
      for(const state of ["consistent","partial","conflict"])
        extra["pages_"+state]=subset.filter(r=>r.image===state).length;
      report.push({mode,group,...totals(subset),...extra});
    }
  }
  return {"rank.csv":dump(rankCheck(rows,pred.main)),"summary.csv":dump(report),"changes.csv":dump(changes),"pages.csv":dump(detail)};
}

function rankCheck(rows,decisions){
  const out=[];
  for(const [i,r] of rows.entries()){
    const k=r.order.indexOf(1);
    const rotated=rotate(r.order,k);
    if(k===0||rotated.some((v,j)=>v!==j+1))continue;
    const c=decisions[i].ranking;
    const loss=c.find(x=>x.k===k).loss;
    out.push({group:r.group,doc:r.doc,n:c.length,needed:k,first_choice:c[0].k,
              better:c.filter(x=>x.loss<loss).length,tied:c.filter(x=>x.loss===loss).length,
              needed_score:loss,minimum:c[0].loss});
  }
  return out;
}

function verifyResults(data,bands,results) {
  function check(valid,label){if(!valid)throw Error(label);}
  const rows=csv(results["pages.csv"]), t=csv(results["summary.csv"]);
  check(rows.length===960 && t.length===24,"incomplete results");
  check(csv(results["rank.csv"]).length===8,"shifted page count");
  check(csv(results["rank.csv"]).filter(r=>r.better==="0").length===2,"top choices");
  check(csv(results["changes.csv"]).length===rows.filter(r=>+r.shift).length,"changes");
  for(const r of rows){
    check(+r.ref_good+ +r.ref_bad+ +r.ref_open===+r.n-1,"edge count");
    check(Math.abs(r.after-r.before)<=1,"one boundary per page");
    check(+r.shift<+r.n && +r.shift>=0,"shift");
  }
  for(const r of t){
    check(+r.after===+r.before+ +r.recovered-r.lost,"balance");
    check(+r.pages===+r.pages_consistent+ +r.pages_partial+ +r.pages_conflict,"coverage");
  }
  const main=t.find(r=>r.group==="all"&&r.mode==="main");
  check(main.recovered==="0"&&main.lost==="9"&&main.after==="95","main");
  const baseline=t.find(r=>r.group==="all"&&r.mode==="base");
  check(baseline.before==="104" && baseline.links_before==="2644" &&
        baseline.ref_good==="1910" && baseline.ref_bad==="14" && baseline.ref_open==="755","S08i");
  for(const group of ["D2","D3"]){
    const same=data.filter(r=>r.group===group).map(r=>r.geometry.map(g=>g.width));
    const a=predict(same), rev=predict(same.slice().reverse()).reverse();
    check(JSON.stringify(a)===JSON.stringify(rev),"cross-page order");
    for(const [i,row] of same.entries()){
      const others=same.filter((_,k)=>k!==i);
      check(propose(row,others).shift===a[i].shift,"excluded page");
      for(let j=0;j<row.length;j++){
        check(rotate(rotate(row,j),row.length-j).every((x,k)=>x===row[k]),"round trip");
      }
    }
  }
  const clean=bands.trim().split(/\r?\n/).map(x=>{
    const f=x.split(",");return [f[0],f[1],f[2],"",f[4]].join(",");
  }).join("\n");
  check(JSON.stringify(occupancy(data,bands))===JSON.stringify(occupancy(data,clean)),"auxiliary fields");
  return true;
}

const dir="docs/S08i";
const packed=f=>gunzipSync(readFileSync(join(dir,f)));
const frozen=packed("frozen.json.gz");
if(createHash("sha256").update(frozen).digest("hex")!=="326812753521c802c281e1910e36941163311b926b1baf600b4623c88022b9c1")
  throw Error("Unexpected S08i manifest");
const docs=JSON.parse(frozen.toString("utf8"));
const bands=packed("bands.csv.gz").toString("utf8");
const out=replay(docs,bands,readFileSync(join(dir,"pages.csv"),"utf8"),readFileSync(join(dir,"strips.csv"),"utf8"));
verifyResults(docs,bands,out);
const dest=process.argv[2];
if(dest)mkdirSync(dest,{recursive:true});
for(const [file,body] of Object.entries(out)){
  if(dest)writeFileSync(join(dest,file),body);
  else if(readFileSync(join("docs/S08j",file),"utf8")!==body)throw Error("Changed "+file);
}
console.log(out["summary.csv"]);
