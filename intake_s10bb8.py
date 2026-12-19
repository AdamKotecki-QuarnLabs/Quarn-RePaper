"""Structural preflight for independently labelled physical cross-cut corpora.
A pass only marks files ready for human review, never proves provenance/labels.
"""
import argparse,hashlib,json,math,re
from pathlib import Path
import numpy as np
from PIL import Image

ID=re.compile(r'^p-[0-9a-f]{16}$')
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def checked(root,rec):
    rel=Path(rec['path'])
    if rel.is_absolute() or '..' in rel.parts:raise ValueError('unsafe path')
    p=(root/rel).resolve()
    if not p.is_relative_to(root.resolve()) or not p.is_file():raise ValueError('missing or unsafe file')
    if sha(p)!=rec['sha256']:raise ValueError('digest mismatch')
    return p

def image_info(p):
    with Image.open(p) as im:
        im.load()
        return im.size,im.mode
def unique(records,key):
    vals=[r[key] for r in records]
    if len(set(vals))!=len(vals):raise ValueError('duplicate '+key)
    return set(vals)

def validate(root,manifest,key):
    root=Path(root)
    if manifest.get('schema')!='repaper-intake-v1':raise ValueError('schema')
    if manifest.get('cut')!='physical_crosscut':raise ValueError('not documented machine cross-cut')
    if manifest.get('source_kind')!='raw_scan':raise ValueError('preview/digital source excluded')
    for k in ('source','permission','acquisition_description','operator','reviewer'):
        if not isinstance(manifest.get(k),str) or not manifest[k].strip():raise ValueError('missing '+k)
    if manifest['operator'].casefold().strip()==manifest['reviewer'].casefold().strip():raise ValueError('reviewer must be distinct')
    evidence=checked(root,manifest['review_evidence'])
    if not evidence.stat().st_size:raise ValueError('empty review evidence')
    pages=manifest['pages'];scans=manifest['scans'];pieces=manifest['pieces']
    if not pages or not scans or not pieces:raise ValueError('empty corpus')
    pageids=unique(pages,'id');scanids=unique(scans,'id');pieceids=unique(pieces,'id')
    unique(pages,'sha256');unique(scans,'sha256');unique(pieces,'sha256')
    pagewh={}
    for p in pages:
        if p['split'] not in ('development','heldout'):raise ValueError('bad split')
        pagewh[p['id']]=image_info(checked(root,p))[0]
    scanwh={p['id']:image_info(checked(root,p))[0] for p in scans}
    wh={};pub=[]
    for p in pieces:
        i=p['id']
        if not ID.fullmatch(i) or p['path']!=f'pieces/{i}.png':raise ValueError('non-anonymous name')
        if p['scan_id'] not in scanids:raise ValueError('missing source scan')
        if p['dpi']<=0:raise ValueError('missing dpi')
        f=checked(root,p)
        with Image.open(f) as im:
            if im.mode!='RGBA':raise ValueError('missing alpha mask')
            arr=np.array(im)
            a=arr[...,3]
            if not np.all((a==0)|(a==255)) or not a.any():raise ValueError('invalid binary mask')
            wh[i]=im.size
        # The crop is the axis-aligned source bounding box, before any deskew.
        box=p['source_bbox']
        if len(box)!=4 or not all(isinstance(v,int) for v in box):raise ValueError('bad scan bbox')
        x,y,w,h=box;sw,sh=scanwh[p['scan_id']]
        if min(x,y)<0 or min(w,h)<=0 or x+w>sw or y+h>sh:raise ValueError('scan bbox out of bounds')
        pub.append({'id':i,'path':p['path'],'sha256':p['sha256'],'dpi':p['dpi']})
    if not key.get('complete'):raise ValueError('key not declared complete')
    poses=key['poses'];neighbors=key['neighbors']
    if unique(poses,'id')!=pieceids:raise ValueError('missing or extra pose')
    location={}
    for p in poses:
        i=p['id'];page=p['page_id']
        if page not in pageids:raise ValueError('unknown page')
        if p.get('review_status')!='confirmed':raise ValueError('unreviewed pose')
        t=np.array(p['transform'],float)
        if t.shape!=(2,3) or not np.isfinite(t).all():raise ValueError('invalid transform')
        lin=t[:,:2];s=np.linalg.norm(lin[:,0])
        if s<=0 or np.linalg.det(lin)<=0 or not np.allclose(lin.T@lin,np.eye(2)*s*s,rtol=.01,atol=1e-8):raise ValueError('not proper similarity')
        w,h=wh[i];pw,ph=pagewh[page]
        corners=np.array([[0,0,1],[w,0,1],[0,h,1],[w,h,1]])@t.T
        # tolerance allows mask bbox empty corners and small scanner registration error
        if (corners.min(0)<-10).any() or (corners.max(0)>np.array([pw+10,ph+10])).any():raise ValueError('pose outside original')
        location[i]=page
    used=set()
    for e in neighbors:
        a,b=e['a'],e['b']
        if a==b or a not in pieceids or b not in pieceids or location[a]!=location[b]:raise ValueError('bad neighbor')
        pair=tuple(sorted((a,b)))
        if pair in used:raise ValueError('duplicate neighbor')
        used.add(pair)
        if e.get('review_status')!='confirmed':raise ValueError('unreviewed neighbor')
    if not used:raise ValueError('empty neighbor graph')
    split={p['id']:p['split'] for p in pages}
    return {'status':'structurally_ready_for_independent_review','pages':len(pages),'pieces':len(pieces),'scans':len(scans),'neighbor_pairs':len(used),'heldout_pieces':sum(split[location[i]]=='heldout' for i in pieceids),'heldout_pages':sum(p['split']=='heldout' for p in pages),'prediction_manifest':{'pieces':sorted(pub,key=lambda x:x['id'])},'warning':'Not proof of physical provenance, independence, graph completeness, or correct transforms. Human review remains mandatory.'}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('root',type=Path);p.add_argument('manifest',type=Path);p.add_argument('key',type=Path);p.add_argument('report',type=Path);a=p.parse_args()
    result=validate(a.root,json.loads(a.manifest.read_text()),json.loads(a.key.read_text()))
    a.report.write_text(json.dumps(result,indent=2)+'\n')
