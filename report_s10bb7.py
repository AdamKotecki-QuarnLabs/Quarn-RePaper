import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,json,sys
s=json.load(open(sys.argv[1]))['summary'];p=json.load(open(sys.argv[2]))['summary']
fig, (a,b)=plt.subplots(1,2,figsize=(12,5.6),layout='constrained',gridspec_kw={'width_ratios':[1.5,1]})
length=['64','128','256','512','full'];labels=['64','128','256','512','Całość']
for key,name,col in [('shape','Obrys','#8795a7'),('ink','Stary nadruk','#4f83b6'),('combined','S02 łączony','#a78dbb'),('stroke','Nowy nadruk','#168f71')]:
    a.plot(labels,[100*s[l][key]['top3']/s[l][key]['n'] for l in length],'.-',label=name,color=col,lw=2)
a.set_title('A. Obserwacja fizycznych pasków',loc='left',fontweight='bold')
a.set_xlabel('Długość widocznego styku (px)');a.set_ylabel('Top 3 — odsetek poprawnych ID (%)')
a.legend(frameon=False,loc='upper left');a.set_ylim(0,49)
x=np.arange(3)
for i,(phase,name,col) in enumerate([('development','P2/P3 (9)','#4f83b6'),('test','P4 (6)','#d68c4b')]):
    vals=[p[phase][k]['xy_top3'] for k in ('geometry','stroke','mixed')]
    bars=b.bar(x+(i-.5)*.35,vals,.32,label=name,color=col);b.bar_label(bars,padding=3)
b.set_xticks(x,['Obrys','Nadruk','Łącznie']);b.set_ylim(0,9);b.set_ylabel('Top 3 — właściwe ID, zwrot i XY')
b.set_title('B. Krótkie fizyczne ścinki',loc='left',fontweight='bold');b.legend(frameon=False)
for ax in (a,b):ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);ax.spines[['top','right']].set_visible(False)
fig.suptitle('S10bb7 — nowy nadruk nie przenosi przewagi na krótkie fizyczne styki',fontweight='bold',fontsize=15)
fig.set_layout_engine('constrained',rect=(0,.06,1,.94))
fig.text(.01,.005,'Próba A: 3 dokumenty, 357 zależnych okien na długość, 119 dla całości. B: 15 archiwalnych par, przybliżone XY. Bez promocji.',fontsize=9)
fig.savefig(sys.argv[3],dpi=150)
