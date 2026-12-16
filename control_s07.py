"""Exploratory whole-page assembly, relabelling and acquisition sensitivity."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
from io import BytesIO
import json
import sys
import numpy as np
from PIL import Image
from run_s07 import load_images, read_key, score, questions, shuffle, SEED
from assemble_s07 import assemble, components, mutual, edge_matrices, render


def canonical(grid):
    return min(grid.tolist(),(grid[:,::-1]^1).tolist())


def predict(images,seed):
    x,inv = shuffle(images,seed)
    winners,edges,info = assemble(x)
    decode = np.argsort(inv)
    pred = [canonical(decode[a]) for a in winners]
    raw = [canonical(decode[a]) for a in edges]
    return pred,raw,info


def accuracy(pred,truth):
    # A global page flip is immaterial. Choose one orientation for the
    # whole page, never individually for each strip or block.
    target = np.asarray(truth)
    a = np.asarray(pred)
    a = max([a,a[:,::-1]^1],key=lambda t:(t==target).sum())
    correct = {}
    for axis in ("right","down"):
        true = set(zip(*questions(target,axis)))
        correct[axis] = len(true.intersection(zip(*questions(a,axis))))
    correct["position"] = int((a==target).sum())
    return correct


def degrade(images,kind):
    if kind=="crop1":
        return images[:,1:-1,1:-1]
    if kind=="original":
        return images
    altered = []
    for a in images:
        f = BytesIO()
        Image.fromarray(a).save(f,format="JPEG",quality=int(kind))
        f.seek(0)
        with Image.open(f) as im:
            altered.append(np.array(im))
    return np.stack(altered)


def sensitivity(images,key,kind):
    x,inv = shuffle(degrade(images,kind))
    grid = inv[key]
    scores = score(x,grid,True)["total"]
    correct = 0
    links = 0
    mats = edge_matrices(x)
    for axis,m in zip(("right","down"),mats):
        valid = set(zip(*questions(grid,axis)))
        valid.update(zip(*questions(grid[:,::-1]^1,axis)))
        pairs = mutual(m)
        links += len(pairs)
        correct += sum(tuple(pair) in valid for pair in pairs)
    data = dict(local_hits=scores["both"]["hits"],single_hits=scores["front"]["hits"],
                mutual=links//2,false_mutual=(links-correct)//2)
    try:
        parts = components(mats)
        data["groups"] = sorted(map(len,parts),reverse=True)
        if len(parts)<=12:
            winners,_,info = assemble(x)
            data["final_ties"] = info["final_ties"]
            if len(winners)==1:
                data["unique_solution"] = accuracy(winners[0],grid)
        else:
            data["stop"] = "more than twelve components: enumeration omitted"
    except ValueError as exc:
        data["stop"] = str(exc)
    return data


def run(folder,paper):
    images = load_images(folder)
    # Construct every prediction before loading reference tables.
    with ProcessPoolExecutor(4) as pool:
        trials = list(pool.map(predict,[images]*10,range(SEED,SEED+10)))
    expected = read_key(folder,paper)
    pred,raw,info = trials[0]
    info["attempts"] = len(trials)
    info["unique_and_same"] = sum(len(p)==1 and p==pred for p,_,_ in trials)
    info["correct"] = sum(len(p)==1 and p[0]==canonical(expected) for p,_,_ in trials)
    info["edge_only_includes_key"] = canonical(expected) in raw
    info["best_edge_only_positions"] = max(accuracy(a,expected)["position"] for a in raw)
    info["solution"] = accuracy(pred[0],expected) if len(pred)==1 else None
    info["prediction_sha256"] = hashlib.sha256(np.asarray(pred,dtype="<u2").tobytes()).hexdigest()
    info["diagnostics"] = {k:sensitivity(images,expected,k) for k in ("original","95","85","crop1")}
    return info


if __name__=="__main__":
    print(json.dumps(run(*sys.argv[1:]),indent=2))
