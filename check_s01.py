"""Reproduce the geometry and blank-paper controls in docs/S01/results.json."""
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image
from repaper import generate, verify, MODES, k95
from test_repaper import oracle


def run():
    results = {}
    with TemporaryDirectory() as tmp:
        for mode in MODES:
            path = Path(tmp) / mode
            t = generate([Image.new("RGB",(1050,1488),"white")],path,mode=mode,seed=713)
            verify(path)
            distinct = len({f.read_bytes() for f in (path / "input").glob("*.png")})
            counts = Counter(d for a,b,d,n in t["contacts"])
            results[mode] = dict(pieces=len(t["pieces"]), distinct_png=distinct,
                                 contacts=counts, exact_rgb=True,
                                 k95_with_answers={d:k95(t,oracle(t,d),d)[0] for d in counts})
        assert results["grid"]["distinct_png"] == 1
        assert results["grid"]["pieces"] == 1200
        assert results["staggered"]["contacts"]["right"] == 2352
    return results


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
