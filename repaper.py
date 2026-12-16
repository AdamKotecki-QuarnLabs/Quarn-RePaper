"""RePaper S01: synthetic cut geometry, ground truth and candidate-list scoring."""
import argparse
import hashlib
import json
import random
from collections import defaultdict
from pathlib import Path

from PIL import Image, ImageOps

MODES = ("strips", "grid", "staggered")


def partition(width, height, columns, rows, mode):
    """Integer pixel boxes in half-open coordinates, ordered by column."""
    if mode not in MODES or not (1 <= columns <= width and 1 <= rows <= height):
        raise ValueError("invalid mode, dimensions or grid size")
    if mode == "staggered" and height < 2 * rows:
        raise ValueError("need at least two pixels per row")
    out = []
    for c in range(columns):
        x0, x1 = c * width // columns, (c + 1) * width // columns
        if mode == "strips":
            cuts = []
        elif mode == "staggered" and c % 2:
            cuts = [(2 * i + 1) * height // (2 * rows) for i in range(rows)]
        else:
            cuts = [i * height // rows for i in range(1, rows)]
        out.append([(x0, a, x1, b) for a, b in zip([0] + cuts, cuts + [height])])
    return out


def contacts(columns):
    """Yield directed adjacencies once, oriented right or down, with overlap."""
    for col in columns:
        for a, b in zip(col, col[1:]):
            yield a, b, "down", a[2] - a[0]
    for left, right in zip(columns, columns[1:]):
        i = j = 0
        while i < len(left) and j < len(right):
            a, b = left[i], right[j]
            n = min(a[3], b[3]) - max(a[1], b[1])
            if n > 0:
                yield a, b, "right", n
            i += int(a[3] <= b[3])
            j += int(b[3] <= a[3])


def digest(im):
    return hashlib.sha256(im.tobytes()).hexdigest()


def generate(pages, output, columns=50, rows=24, mode="grid", seed=1):
    """Expose PNG files only in input/. Keep labels and seed outside that directory."""
    if not pages:
        raise ValueError("empty input")
    out = Path(output)
    out.mkdir(parents=True, exist_ok=False)
    images = out / "input"
    images.mkdir()
    geometry = [partition(*p.size, columns, rows, mode) for p in pages]
    rng = random.Random(seed)
    boxes = [(i, box) for i, g in enumerate(geometry) for col in g for box in col]
    rng.shuffle(boxes)
    ids = {key: f"{i:08x}" for i, key in enumerate(boxes)}
    truth = {"schema": 1, "mode": mode, "seed": seed, "columns": columns,
             "rows": 1 if mode == "strips" else rows, "pieces": {}, "contacts": [],
             "pages": [{"size": list(p.size), "sha256_rgb": digest(p.convert("RGB"))}
                       for p in pages]}
    for (page, box), uid in ids.items():
        tile = pages[page].crop(box).convert("RGB")
        tile.info.clear()
        tile.save(images / (uid + ".png"))
        truth["pieces"][uid] = {"page": page, "box": list(box)}
    for page, g in enumerate(geometry):
        for a, b, side, n in contacts(g):
            truth["contacts"].append([ids[page, a], ids[page, b], side, n])
    (out / "truth.json").write_text(json.dumps(truth, sort_keys=True), encoding="utf-8")
    return truth


def verify(output):
    """Use known coordinates to audit lossless generation. No placement inference."""
    out = Path(output)
    t = json.loads((out / "truth.json").read_text(encoding="utf-8"))
    pages = [Image.new("RGB", meta["size"]) for meta in t["pages"]]
    masks = [Image.new("L", im.size) for im in pages]
    for uid, piece in t["pieces"].items():
        i, box = piece["page"], tuple(piece["box"])
        a, b, c, d = box
        if not (0 <= i < len(pages) and 0 <= a < c <= pages[i].width
                and 0 <= b < d <= pages[i].height) or masks[i].crop(box).getbbox():
            raise ValueError("invalid placement or overlap")
        with Image.open(out / "input" / (uid + ".png")) as tile:
            if tile.size != (c-a, d-b):
                raise ValueError("wrong tile size")
            pages[i].paste(tile, box)
        masks[i].paste(255, box)
    for im, mask, meta in zip(pages, masks, t["pages"]):
        if mask.getextrema() != (255, 255) or digest(im) != meta["sha256_rgb"]:
            raise ValueError("missing pixels or image mismatch")
    return pages


def k95(truth, rankings, side):
    """Smallest k retaining >=95% of true contacts. None if unattainable.

    rankings maps source tile IDs to ordered candidates for the selected side.
    Score one page and one direction at a time; missing predictions are misses.
    """
    if side not in ("down", "right"):
        raise ValueError("unknown side")
    targets = defaultdict(set)
    for src, dst, direction, _ in truth["contacts"]:
        if direction == side:
            targets[src].add(dst)
    pieces = truth["pieces"]
    found = defaultdict(list)
    totals = defaultdict(int)
    for src, options in rankings.items():
        if src not in pieces or len(set(options)) != len(options) or any(
                x not in pieces or x == src for x in options):
            raise ValueError("invalid candidate IDs")
    for src, correct in targets.items():
        page = pieces[src]["page"]
        totals[page] += len(correct)
        found[page].extend(k for k, dst in enumerate(rankings.get(src, []), 1)
                           if dst in correct)
    result = {}
    for page, count in totals.items():
        need = (95 * count + 99) // 100
        result[page] = sorted(found[page])[need-1] if len(found[page]) >= need else None
    return result


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("output", type=Path)
    cli.add_argument("files", nargs="*", type=Path)
    cli.add_argument("--columns", type=int, default=50)
    cli.add_argument("--rows", type=int, default=24)
    cli.add_argument("--mode", choices=MODES, default="grid")
    cli.add_argument("--seed", type=int, default=1)
    args = cli.parse_args()
    pages = []
    for path in args.files:
        with Image.open(path) as im:
            pages.append(ImageOps.exif_transpose(im).convert("RGB"))
    if not pages:
        pages.append(Image.new("RGB", (1050, 1485), "white"))
    t = generate(pages, args.output, args.columns, args.rows, args.mode, args.seed)
    print(f'{len(verify(args.output))} verified pages, {len(t["pieces"])} pieces, '
          f'{len(t["contacts"])} contacts')
