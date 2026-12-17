"""Generate an experimental, local review queue alongside unaltered S08c exports."""
from pathlib import Path
import argparse
import json
import numpy as np
from assemble_s07 import mirror
from export_s08c import export as original
from review_s08e import describe, ranked


def marker(view, edge):
    axis,i,j = edge
    cell = {t//2:(r,c) for r,c,t in view}
    a,b = cell[i//2],cell[j//2]
    h = max(r for r,c in cell.values())+1
    w = max(c for r,c in cell.values())+1
    (r,c),(s,d) = sorted((a,b))
    if (s-r,d-c)!=(axis,1-axis):
        raise ValueError("Invalid seam")
    return w,h,d,s,d+axis,s+1-axis


def figure(view,edge,index,side):
    w,h,x,y,u,v = marker(view,edge)
    name = f"group_{index:04}_side{side}.png"
    return (f'<figure><figcaption>Strona {side} · <a href="{name}">Oryginalny PNG</a></figcaption>'
            f'<div><img src="{name}" alt="Grupa {index}, strona {side}" loading="lazy">'
            f'<svg viewBox="0 0 {w} {h}" preserveAspectRatio="none" aria-hidden="true">'
            f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="#db3525" stroke-width="3" '
            'vector-effect="non-scaling-stroke"/></svg></div></figure>')


def page(parts,queue):
    sections = []
    for order,row in enumerate(queue,1):
        k,edge = row["index"],row["witness"]
        p = parts[k]
        sections.append(f'<section><h2>{order}. Grupa {k} · {len(p)} ścinków</h2>'
                        f'<p>Styk ścinków {edge[1]//2} i {edge[2]//2} · '
                        f'siła połączenia {row["combined"]:.5f}</p><article>'
                        +figure(p,edge,k,1)+figure(mirror(p),edge,k,2)+'</article></section>')
    return """<!doctype html><html lang="pl"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RePaper · Kontrola grup</title>
<style>body{max-width:1180px;margin:auto;padding:20px;font:16px/1.5 system-ui;background:#eff4f7;color:#142f47}
h1,h2{line-height:1.2}h2{font-size:20px}a{color:#00665d}section{background:white;padding:16px;margin:20px 0}
article{display:grid;grid-template-columns:1fr 1fr;gap:12px}figure{min-width:0;margin:0}div{position:relative;background:#d6e1e5}
img{width:100%;display:block}svg{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
input:checked~section svg{display:none}@media(max-width:680px){article{grid-template-columns:1fr}}</style>
<h1>RePaper · Kontrola grup</h1><p>Eksperymentalna kolejność S08e. Czerwona linia wskazuje jedno miejsce do sprawdzenia.
Wynik zerowy może wynikać z jasnego tła. Przy remisie kolejność jest umowna. Szare pola są lukami. Numery ścinków odpowiadają parom zdjęć od zera.
Obejrzyj też pozostałe styki obu stron.</p>
<input id="hide" type="checkbox"><label for="hide"> Ukryj linie</label>""" + (
        "".join(sections) or "<p>Brak grup z co najmniej czterema ścinkami.</p>") + "</html>"


def export(pairs,dest):
    record = original(pairs,dest)
    out = Path(dest)
    queue = ranked(describe(pairs.reshape(-1,*pairs.shape[2:]),record["parts"]))
    for r in queue:
        r.pop("tie")
    (out/"queue.json").write_text(json.dumps(queue,indent=2)+"\n")
    (out/"review.html").write_text(page(record["parts"],queue),encoding="utf-8")
    return queue


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input")
    cli.add_argument("output")
    args = cli.parse_args()
    export(np.load(args.input,allow_pickle=False),args.output)
