"""Single-page map of the classification results. All coordinates come from the key."""
import sys,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from maps_s09c2 import COLORS
from score_s09c2 import OUT
from blind_s09c1 import FONT
def build(work,out):
    r=json.loads((OUT/'results.json').read_text())['sorting']
    im=Image.new('RGB',(1740,1166),'white')
    d=ImageDraw.Draw(im);navy='#142E44'
    def txt(x,y,s,size=27,b=False,color=navy):
        font=ImageFont.truetype(FONT if b else FONT.replace('700Bold','400Regular'),size)
        assert d.textlength(s,font=font)+x<1730
        d.text((x,y),s,font=font,fill=color,anchor='lt')
    d.rectangle((0,0,1740,151),fill=navy)
    txt(40,27,'REPAPER    /    S09c.2      •      GPT-6.3 ASTRA      /      1231 ŚCINKÓW',23,True,'#9AE8CE')
    txt(40,78,'Które ścinki trafiły na właściwą stronę?',47,True,'white')
    for j,(doc,name) in enumerate(zip(r['docs'],['Regulamin','Biuletyn YFU','List do rodziców'])):
        x=40+562*j
        txt(x,187,doc+'   /   '+name,30,True)
        im.paste(Image.open(work/(doc+'.png')).resize((536,702),Image.Resampling.LANCZOS),(x,238))
        v=r['by_doc'][doc]
        txt(x,960,f"{v['correct']} dobrze   ·   {v['wrong']} bł.   ·   {v['refused']} bez decyzji",24,True)
    for k,(tag,label) in enumerate([('correct','Trafienie'),('wrong','Błąd'),('abstain','Bez decyzji'),('missing','Brak w koszu')]):
        x=40+417*k
        d.rectangle((x,1027,x+32,1059),fill=COLORS[tag]);txt(x+45,1030,label,26,True)
    txt(40,1104,'Położenia z klucza symulacji. Kolory pokazują wyniki sortowania. Cięcie wirtualne 4 × 38 mm na skanach D2.',25)
    im.save(out/'RePaper_S09c2_sortowanie.png')
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
