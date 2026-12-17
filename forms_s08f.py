"""Non-personal, synthetic fixtures with independently populated cells."""
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from run_s07 import N,SEED,SHAPE
from transfer_s07 import split_pair

W,H = 1710,2200
NAMES = ("STOCK LEVELS","DELIVERY LOG","ORDER REGISTER","AUDIT LIST","SERVICE LOG")
ITEMS = ("Adapter","Cable","Sensor","Battery","Charger","Module","Bracket","Panel",
         "Button","Handle","Monitor","Camera","Speaker","Printer","Display","Dock")
HEADS = ("Index","Item","Batch","Units","Zone","Rate","Code","Ref")


@lru_cache(None)
def font(size):
    return ImageFont.load_default(size=size)


def sheet(template,copy,side):
    rng = np.random.default_rng([SEED,87,template,copy,side])
    image = Image.new("L",(W,H),255)
    draw = ImageDraw.Draw(image)
    left = 43+template*9+side*7
    right = W-51-template*6
    top = 168+template*26+side*31
    pitch = (51,63,46,74,56)[template]+3*side
    widths = np.array([(10,25,14,12,11,12,10,10),(10,22,18,16,13,14,14),
                       (12,24,16,11,10,15),(10,22,21,17,12,15,12,11),
                       (13,30,18,12,16,12,12)][template])
    xs = (left+np.cumsum(np.r_[0,widths])*(right-left)/widths.sum()).astype(int).tolist()
    draw.rectangle((left,43,right,96),fill=45)
    draw.text((left+16,50),NAMES[template]+"  /  "+("RECEIPTS" if not side else "RETURNS"),
              font=font(34),fill=255)
    draw.text((left+4,110),f"Internal sample   /   Record {rng.integers(100000,1000000)}",
              font=font(23),fill=40)
    rows = (H-top-85)//pitch
    bottom = top+rows*pitch
    draw.rectangle((left,top,right,top+pitch),fill=213)
    for x in xs:
        draw.line((x,top,x,bottom),fill=48,width=2)
    for r in range(rows+1):
        y = top+pitch*r
        draw.line((left,y,right,y),fill=48,width=2)
        if r==rows:
            continue
        vals = HEADS if not r else (
            f"{r:03}",str(rng.choice(ITEMS))+f" {rng.integers(10,100)}",
            f"{rng.integers(100000,1000000)}",str(rng.integers(1,9900)),
            "Z"+str(rng.integers(10,99)),f"{rng.integers(1,999)}.{rng.integers(10,100)}",
            f"{rng.integers(1000,10000)}",f"{rng.integers(1000,10000)}")
        for x,label in zip(xs[:-1],vals):
            draw.text((x+10,y+(pitch-25)//2),label,font=font(23),fill=16)
    draw.text((left,H-62),"RePaper   /   Synthetic data   /   "+NAMES[template],
              font=font(23),fill=66)
    return np.asarray(image)


def forms():
    pages = [split_pair(sheet(t,c,0),sheet(t,c,1)) for t in range(5) for c in range(5)]
    return np.concatenate(pages),np.arange(0,2*N*25,2).reshape(25,*SHAPE)


def groups(rep):
    rng = np.random.default_rng([SEED,88,rep])
    same = np.arange(25).reshape(5,5)
    mixed = np.stack([rng.permutation(g) for g in same],axis=1)
    return {"mixed":mixed,"same":same}
