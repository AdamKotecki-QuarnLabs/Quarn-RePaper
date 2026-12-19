import json,sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
d=json.load(open(sys.argv[1]))['summary']
names=['S02 obrys','S02 nadruk','S02 łączony','Nowy nadruk','Papier','Obrys+nadruk','Obrys+nadruk+papier']
keys=['shape','ink','combined','stroke','paper','fusion','fusion_paper']
fig,ax=plt.subplots(figsize=(11,6.3),layout='constrained')
x=np.arange(len(keys));colors=['#708ba7']*3+['#168f71','#b3bdc8','#a08cc0','#a08cc0']
for j,(k,color) in enumerate(zip(keys,colors)):
    vals=[d[k]['top1'],d[k]['top3'],d[k]['chain_correct']]
    for i, val in enumerate(vals):
        bar=ax.bar(j+(i-1)*.24,val,width=.22,color=color,alpha=[.6,1,.35][i],label=['Top 1','Top 3','Poprawne styki łańcucha'][i] if j==0 else None)
        ax.bar_label(bar,padding=3,fontsize=9)
ax.set_xticks(x,names,rotation=16,ha='right');ax.set_ylabel('Potwierdzone połączenia / 119')
ax.set_ylim(0,55);ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False)
ax.set_title('RePaper S10bb6 — fizyczne paski DocDataset',loc='left',fontweight='bold',fontsize=17)
ax.legend(loc='upper left',frameon=False,ncol=3,fontsize=9)
fig.text(.01,.005,'3 dokumenty • 122 paski • 119 znanych styków • 0 kompletnych stron • próba pomocnicza, bez promocji',fontsize=9)
fig.savefig(sys.argv[2],dpi=150)
