"""P4 transfer: frozen S10an score and S10aq models, scaled geometry only."""
import argparse
from pathlib import Path
import search_s10an as search
from learn_s10aq import rerank

def generate(folder,out):
    search.MIN_ROWS,search.SEP,search.MARGIN,search.TOLERANCE=37,7,4,7.
    search.generate(folder,out)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path);p.add_argument('matrix',type=Path)
    p.add_argument('rank',type=Path);p.add_argument('old',type=Path);p.add_argument('new',type=Path)
    a=p.parse_args()
    generate(a.folder,a.matrix)
    rerank(a.folder,a.matrix,a.old,a.new,a.rank,1.,37)
