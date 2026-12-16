"""Train only on the assigned pages. Persist numeric trees without pickle."""
import json
from pathlib import Path
import numpy as np
from features_s04 import SEED, COARSE, split_pages


def get(cache, group, page):
    with np.load(Path(cache)/f"{group}_{page}.npz", allow_pickle=False) as f:
        return f["x"], f["y"]


def folds():
    parts = split_pages()
    d3 = set(sum(parts["D3"], []))
    for k, test in enumerate(parts["D3"]):
        yield str(k), sorted(d3 - set(test)), "D3", test
    yield "external", sorted(d3), "D2", parts["D2"]


def fit(x, y):
    from sklearn.ensemble import HistGradientBoostingClassifier
    clf = HistGradientBoostingClassifier(max_iter=100, learning_rate=.08,
        max_leaf_nodes=15, min_samples_leaf=40, l2_regularization=2,
        early_stopping=False, random_state=SEED)
    return clf.fit(x, y, sample_weight=np.where(y, 10., 1.))


def export(clf):
    trees = []
    for (predictor,) in clf._predictors:
        nodes = []
        for n in predictor.nodes:
            if n["is_categorical"]:
                raise ValueError("Numeric trees required")
            if n["is_leaf"]:
                nodes.append([float(n["value"])])
            else:
                nodes.append([int(n["feature_idx"]), float(n["num_threshold"]),
                              int(n["left"]), int(n["right"])])
        trees.append(nodes)
    return dict(nfeatures=int(clf.n_features_in_), intercept=float(clf._baseline_prediction.item()),
                trees=trees)


def predict(model, x):
    if not np.isfinite(x).all() or x.shape[-1] != model["nfeatures"]:
        raise ValueError("Invalid feature vector")
    data = x.reshape(-1, x.shape[-1])
    score = np.full(len(data), model["intercept"], dtype=float)
    for tree in model["trees"]:
        stack = [(0, np.arange(len(data)))]
        while stack:
            index, ids = stack.pop()
            node = tree[index]
            if len(node) == 1:
                score[ids] += node[0]
            elif len(ids):
                col, threshold, left, right = node
                take = data[ids, col] <= threshold
                stack.extend([(left, ids[take]), (right, ids[~take])])
    return score.reshape(x.shape[:-1])


def train(cache, output):
    out = Path(output)
    out.mkdir(exist_ok=True, parents=True)
    for label, train_ids, test_set, test_ids in folds():
        if test_set == "D3" and set(train_ids) & set(test_ids):
            raise ValueError("Page leakage")
        blocks = [get(cache, "D3", name) for name in train_ids]
        x = np.concatenate([a.reshape(-1, a.shape[-1]) for a, _ in blocks])
        y = np.concatenate([b.ravel() for _, b in blocks])
        del blocks
        for key, n in [("full", x.shape[1]), ("coarse", COARSE)]:
            clf = fit(x[:, :n], y)
            saved = export(clf)
            saved.update(fold=label, training=train_ids, source="D3", pairs=len(y), true=int(y.sum()))
            path = out / f"{key}_{label}.json"
            path.write_text(json.dumps(saved, separators=(",", ":"), allow_nan=False)+"\n")
            chk = get(cache, test_set, test_ids[0])[0][..., :n].reshape(-1, n)
            np.testing.assert_allclose(predict(json.loads(path.read_text()), chk),
                                       clf.decision_function(chk), atol=1e-10)
            print(label, key, len(train_ids), len(y), int(y.sum()), flush=True)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cache")
    parser.add_argument("output")
    args = parser.parse_args()
    train(args.cache, args.output)
