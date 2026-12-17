"""Common-support check, with frozen page mappings."""
import numpy as np
from score_s09c2 import OUT,read,parse,score_groups,json
def compare():
    rows=read('c_key.csv')
    g,invalid=parse((OUT/'c_response.txt').read_text())
    other=list((OUT/'style.txt').read_text().strip())
    r,good=score_groups(rows,g,invalid)
    s,base=score_groups(rows,other,[])
    common=(np.array(g)!='.')&(np.array(other)!='.')
    d=dict(common=int(common.sum()),agent=int(good[common].sum()),style=int(base[common].sum()),style_total=s)
    (OUT/'control.json').write_text(json.dumps(d,indent=2)+'\n')
    print({k:v for k,v in d.items() if k!='style_total'})
if __name__=='__main__':compare()
