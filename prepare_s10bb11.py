"""Private preparation. Never provide this root or private keys to a prediction worker."""
import argparse,hashlib,io,json,zipfile
from pathlib import Path
import numpy as np
from PIL import Image
from pairing_static_s10bb11 import read_exact
SEED=2026121911
def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(out,key,arrays,labels):
    np.savez_compressed(out,**arrays)
    key.write_text(json.dumps(labels,indent=2)+'\n')
def arr(d):
    assert not d['fortran']
    return np.frombuffer(d['data'],dtype={'i8':'<i8','u1':'u1'}[d['dtype']['code']]).reshape(d['shape'])
def pairing(raw,inp,private):
    d=read_exact(raw); rng=np.random.default_rng(SEED);order=rng.permutation(len(d['img_all']));inv=np.argsort(order)
    images={f'i{k:03}':arr(d['img_all'][i]) for k,i in enumerate(order)}
    images.update({f'c{k:03}':arr(d['full_pcd_all'][i]) for k,i in enumerate(order)})
    key={'pairs':[[int(inv[a]),int(inv[b])] for a,b in d['GT_pairs']]}
    save(inp/'pairing.npz',private/'pairing.json',images,key)
def dunhuang(raw,inp,private):
    assert digest(raw)=='ad286f3484f13d39985099ab110ae9dba531c5299ba2f1ec5274df83011ea949'
    with zipfile.ZipFile(raw,metadata_encoding="gb18030") as z:
        names=sorted(n for n in z.namelist() if '/真实缀合组/' in n and n.lower().endswith(('.jpg','.jpeg','.png')) and not Path(n).stem.startswith('总图'))
        assert len(names)==119
        rng=np.random.default_rng(SEED+1);order=rng.permutation(len(names));groups={};images={}
        for k,i in enumerate(order):
            name=names[i]
            with Image.open(io.BytesIO(z.read(name))) as im:
                im=im.convert('RGBA');im.thumbnail((512,512));images[f'i{k:03}']=np.array(im)
            g=str(Path(name).parent);groups.setdefault(g,[]).append(k)
        assert len(groups)==45
        save(inp/'dunhuang.npz',private/'dunhuang.json',images,{'groups':list(groups.values())})
def cumcm(manifest,source,keypath,inventory,inp,private):
    m=json.loads(manifest.read_text());key=json.loads(keypath.read_text())['sheets']; hashes=json.loads(inventory.read_text())['file_sha256']
    for page in ('3','4'):
        rec=sorted((n,p) for n,_,p in m if n.startswith('B/附件'+page+'/') and n.endswith('.bmp'))
        assert len(rec)==209
        images=[]
        for n,p in rec:
            f=source/p; assert digest(f)==hashes[n]
            with Image.open(f) as im:assert im.size==(72,180);images.append(np.array(im.convert('L')))
        order=np.random.default_rng(SEED+int(page)).permutation(209);inv=np.argsort(order)
        grid=inv[np.array(key[page]['grid'])];assert sorted(grid.flat)==list(range(209))
        save(inp/f'cumcm{page}.npz',private/f'cumcm{page}.json',{'images':np.array(images)[order]},{'grid':grid.tolist()})
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for n in ('root','extracted','out'):p.add_argument(n,type=Path)
    a=p.parse_args();inp=a.out/'input';private=a.out/'private'
    inp.mkdir(parents=True,exist_ok=True);private.mkdir(parents=True,exist_ok=True)
    pairing(a.root/'raw/real_dataset_all.pkl',inp,private)
    dunhuang(a.root/'raw/dunhuang.zip',inp,private)
    cumcm(a.extracted/'official/manifest.json',a.extracted,a.root/'cumcm_keys_PRIVATE.json',Path(__file__).parent/'docs/S10bb10/cumcm_inventory.json',inp,private)
