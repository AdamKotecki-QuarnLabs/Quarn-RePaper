"""Private D2 review pack. No model changes here. Never publish scans with the source."""
from pathlib import Path
import base64,csv,sys,json,zipfile
import numpy as np
import cv2 as cv
from audit_s08l import verify_lock,readrows,OUT,digest,ROOT

def png(array):
    return cv.imencode('.png',array,[cv.IMWRITE_PNG_COMPRESSION,3])[1].tobytes()

def export(folder,raw,out):
    folder,raw,out=map(Path,(folder,raw,out))
    verify_lock(folder)
    rows=readrows(OUT/'pages.csv')
    with (out/'RePaper_S08l_wyniki.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.writer(f,delimiter=';')
        writer.writerow(['D2','Metoda','Piksele w ocenie','Trafienia','Błędnie dodane','Pominięte','Poprawne tło','Precyzja','Czułość','F1'])
        for r in rows:
            writer.writerow([r[k].replace('.',',') for k in r])
    lookup={r['doc']:r['sha256'] for r in readrows(ROOT/'S08k/whole.csv') if r['group']=='D2' and r['shift']=='0'}
    tiles=[];info=[]
    with zipfile.ZipFile(out/'RePaper_S08l_warstwy.zip','w') as bundle:
        bundle.writestr('Czytaj.txt','''RePaper S08l. Każdy folder zawiera niezmienioną rekonstrukcję S08i (skan.png) oraz oddzielne warstwy PNG w jej rozmiarze. Nałóż wybraną warstwę na skan w miejscu (0,0).
Czerwony kolor oznacza nadruk zaproponowany przez model. Pozostałe piksele są przezroczyste. Niebieska maska obejmuje wszystkie piksele, w których można było zaproponować nadruk. Oba modele pracują osobno. Warstwy zawierają też propozycje, których nie dało się sprawdzić. Nie są dowodem treści dokumentu. Oryginał przed zniszczeniem służy wyłącznie do porównania w przeglądarce przykładów D2.\n''')
        for f in sorted(folder.glob('D2_D???.npz')):
            d=f.stem.split('_')[1]
            z=dict(np.load(f));r=dict(np.load(f.with_suffix('.ref.npz')));a=dict(np.load(f.with_suffix('.pred.npz')))
            base=raw/f'D2_{d}_00.png'
            if not base.exists():
                base=raw/f'D2_{d}.png'
            assert digest(base)==lookup[d]
            bundle.write(base,d+'/skan.png')
            flags=z['T'].astype('u1')
            for n,m in enumerate(['linear','direct','diffusion'],1):
                flags|=((a[m]>=.5).astype('u1')<<n)
            for bit,name in [(1,'maska'),(4,'siec'),(8,'dyfuzja')]:
                layer=np.zeros((*z['shape'],4),'u1')
                for t,(_,x,y) in zip(flags,z['C']):
                    layer[y:y+32,x:x+32][(t&bit)>0]=[219,151,35,180] if bit==1 else [45,45,214,255]
                assert np.count_nonzero(layer[:,:,3])==np.count_nonzero(flags&bit)
                bundle.writestr(d+'/'+name+'.png',png(layer))
            for j in np.flatnonzero(r['ok']):
                pos,x,y=map(int,z['C'][j]);t=z['T'][j]
                err=[int(((a[m][j]>=.5)!=(r['Y'][j]<160))[t].sum()) for m in ['linear','direct','diffusion']]
                info.append([d,int(j),pos,x,y,int(t.sum()),*err])
                tiles.append(np.stack([flags[j],r['Y'][j],z['X'][j]],-1))
    image=np.zeros((((len(tiles)+79)//80)*32,80*32,3),'u1')
    for j,tile in enumerate(tiles):
        y,x=divmod(j,80)
        image[y*32:y*32+32,x*32:x*32+32]=tile
    coded=base64.b64encode(png(image)).decode()
    template=(OUT/'review.html').read_text()
    (out/'RePaper_S08l_przyklady.html').write_text(template.replace('DATA_ROWS',json.dumps(info)).replace('DATA_IMG',coded))

if __name__=='__main__':
    export(*sys.argv[1:])
