"""Digital check only. DARPA silhouettes, rendered frames, artificial backs and camera geometry."""
import sys,json,subprocess
from pathlib import Path
import numpy as np
from ends_s08l2 import parts
from tray_s09b import cv,run,W,H,X,Y,PW,PH,save
from frame_s09b import generate

def prepare(folder,scan):
    generate(folder/'tray.pdf')
    subprocess.run(['pdftoppm','-r','300','-png',str(folder/'tray.pdf'),str(folder/'frame')],check=True)
    mask=[(k,v) for k,v in parts(scan) if len(v)>360][:48]
    assert len(mask)==48
    return mask

def exposure(root,data,face,case):
    im=cv.imread(str(root/('frame-1.png' if face=='A' else 'frame-2.png')))
    h,w=im.shape[:2]
    x,y=round(w*X/W),round(h*Y/H)
    patch=im[y:h-y,x:w-x].copy()
    patch[:]=[196,90,35]
    truth=[]
    for i,(tag,img) in enumerate(data):
        if face=='B' and case=='lost' and i%8==0:
            continue
        tx=(i%8+.5)*PW/8
        ty=(i//8+.5)*PH/6
        if case=='slip' and i%8==0:
            tx+=2
        if face=='B' and case=='swap' and i<2:
            tx=(1-i+.5)*PW/8
        if face=='B' and case=='parallel' and i in (0,7):
            tx=(7-i+.5)*PW/8
        if face=='B' and case=='cycle' and i not in (0,7):
            group=[j for j in range(48) if j%7==i%7 and j not in (0,7)]
            j=group[(group.index(i)+1)%len(group)]
            tx,ty=(j%8+.5)*PW/8,(j//8+.5)*PH/6
        height,width=img.shape[:2]
        tr=cv.getRotationMatrix2D((width/2,height/2),(i%7-3)*6.,.75)
        tr[:,2]+=[tx*patch.shape[1]/PW-width/2,ty*patch.shape[0]/PH-height/2]
        top=max(0,int(ty*patch.shape[0]/PH-220));left=max(0,int(tx*patch.shape[1]/PW-150))
        tr[:,2]-=[left,top]
        block=patch[top:top+440,left:left+300]
        area=cv.warpAffine(img,tr,(block.shape[1],block.shape[0]),flags=cv.INTER_NEAREST)
        m=area[:,:,3]>0
        block[m]=area[m,:3] if face=='A' else [244,244,244]
        rr,cc=np.where(m)
        truth.append((i,(cc.mean()+left)*PW/patch.shape[1],(rr.mean()+top)*PH/patch.shape[0]))
    im[y:h-y,x:w-x]=patch if face=='A' else cv.flip(patch,1)
    src=np.float32([[0,0],[w,0],[w,h],[0,h]])
    dst=np.float32([[105,65],[w-40,98],[w-80,h-55],[32,h-135]] if face=='A'
                   else [[30,128],[w-58,53],[w-40,h-127],[89,h-60]])
    im=cv.warpPerspective(im,cv.getPerspectiveTransform(src,dst),(w,h),borderValue=(215,215,215))
    if face=='B':
        im=cv.rotate(im,cv.ROTATE_90_CLOCKWISE)
    path=root/(face+'_'+case+'.jpg')
    cv.imwrite(str(path),im,[cv.IMWRITE_JPEG_QUALITY,93])
    return path,truth

def identities(items,truth):
    mapping={}
    for k,item in items.items():
        x,y=np.array(item['center'])/12
        dist,i=min((np.hypot(x-u,y-v),j) for j,u,v in truth)
        assert dist<.5,(dist,i)
        mapping[k]=i
    assert len(mapping)==len(set(mapping.values()))==len(truth)
    return mapping

def check(folder,scan):
    from edges_s09a import read
    data=prepare(folder,scan)
    a,at=exposure(folder,data,'A','fixed')
    result=[]
    for case in ('fixed','slip','lost','swap','parallel','repeat','cycle'):
        b,bt=exposure(folder,data,'B',case)
        out=folder/case
        info=run(a,b,out,again=exposure(folder,data,'A','slip')[0] if case=='repeat' else None)
        ma=identities(info['A_positions'],at)
        mb=identities(info['B_positions_in_A_coords'],bt)
        accepted=[r for r in read(out/'pairs.csv') if r['decision']=='candidate']
        correct=sum(ma[int(r['a'])]==mb[int(r['b'])] for r in accepted)
        result.append(dict(case=case,A=len(ma),B=len(mb),proposals=len(accepted),right=correct,
                           wrong=len(accepted)-correct,unresolved_A=len(ma)-len(accepted),
                           max_marker_error_mm=max(info['A']['max_error_mm'],info['B']['max_error_mm'])))
        print(result[-1],flush=True)
    path=Path(__file__).parent/'docs/S09b/tray.json'
    path.write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    check(*map(Path,sys.argv[1:]))
