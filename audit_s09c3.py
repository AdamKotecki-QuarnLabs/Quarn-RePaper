"""Re-read delivered PNGs and compare every patch with its pixel sources."""
from trial_s09c3 import *
from eval_s09c3 import read

def audit(pdf,folder):
    rows=read('key.csv')
    originals=list(pages(pdf))
    labels=maskmap(originals[0].shape)
    identical=0;bad=0;total=0
    for j,row in enumerate(read('choices.csv')):
        if j%5==0:
            with Image.open(folder/f'{1+j//5:02}.png') as im:board=np.array(im.convert('L'))
        x,y=int(row['x']),int(row['y'])
        region=labels[y:y+168,x:x+78]
        l,r=[rows[int(row[i])-1] for i in ('left','right')]
        assert set(np.unique(region))=={int(l['piece']),int(r['piece'])}
        m=region==int(l['piece'])
        def source(record):
            return originals[int(record['doc'][1:])-1][y:y+168,x:x+78]
        for k,letter in enumerate('ABCDE'):
            top=53+j%5*360;start=97+217*k
            image=board[top:top+336,start:start+156]
            right=rows[int(row[letter])-1]
            assert right['piece']==r['piece']
            expected=np.where(m,source(l),source(right))
            mismatch=int((image!=expected.repeat(2,axis=0).repeat(2,axis=1)).sum())
            bad+=mismatch
            same=np.array_equal(source(l),image[::2,::2])
            assert same==(letter==row['truth'])
            identical+=same;total+=1
    assert bad==0
    return dict(previews=total,misplaced_pixels=bad,identical_to_original=identical,different=total-identical)
if __name__=='__main__':
    out=audit(*map(Path,sys.argv[1:]))
    (OUT/'audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
