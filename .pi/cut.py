# Cuts each start and end pair in raw/ into two matching photos for the page: lines them up on the part that doesn't
# move, crops both to the same box around the man, and saves OUT/NAME-1.webp, OUT/NAME-2.webp and OUT/NAME-s.webp.
# Use: uv run -q --no-project --with pillow --with numpy python .pi/cut.py img [NAME ...]
import sys
from pathlib import Path
import numpy as np
from PIL import Image

RAW = Path(__file__).parent / "photos/raw"
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
# The part that stays still, as left, top, right, bottom fractions of each half.
STILL = {"incline": (0, .55, 1, 1), "csrow": (0, .62, .55, 1), "bench": (0, .6, 1, 1), "onerow": (0, .6, 1, 1),
         "wide": (.2, .6, .8, 1), "close": (0, .55, 1, 1), "raise": (.2, .75, .8, 1), "curl": (.2, .7, .8, 1), "hammer": (.2, .7, .8, 1),
         "split": (0, .85, 1, 1), "rdl": (.2, .85, .8, 1), "ohp": (.2, .75, .8, 1), "calf": (.3, .8, 1, 1), "crunch": (0, .65, 1, 1), "row": (.55, .3, 1, 1)}
REACH = 60

def grey(img): return np.asarray(img.convert("L"), dtype=np.float32)

def shift(a, b, box):
    h, w = a.shape
    l, t, r, d = int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)
    l, t, r, d = max(l, REACH), max(t, REACH), min(r, w - REACH), min(d, h - REACH)
    part, best = a[t:d:2, l:r:2], None
    for dy in range(-REACH, REACH + 1, 2):
        for dx in range(-REACH, REACH + 1, 2):
            cost = np.abs(part - b[t + dy:d + dy:2, l + dx:r + dx:2]).mean()
            if best is None or cost < best[0]: best = (cost, dx, dy)
    _, cx, cy = best
    for dy in range(cy - 2, cy + 3):
        for dx in range(cx - 2, cx + 3):
            if abs(dx) > REACH or abs(dy) > REACH: continue
            cost = np.abs(part - b[t + dy:d + dy:2, l + dx:r + dx:2]).mean()
            if cost < best[0]: best = (cost, dx, dy)
    return best

for name in sys.argv[2:] or STILL:
    pair = Image.open(RAW / f"{name}.png").convert("RGB")
    w, h = pair.width // 2, pair.height
    one, two = pair.crop((0, 0, w, h)), pair.crop((w, 0, 2 * w, h))
    cost, dx, dy = shift(grey(one), grey(two), STILL[name])
    moved = Image.new("RGB", (w, h), (4, 2, 1)); moved.paste(two, (-dx, -dy))
    both = np.maximum(grey(one), grey(moved)) > 26
    # A row or column counts when more than a few of its pixels are lit, so that stray noise doesn't.
    rows, cols = np.where(both.sum(1) > 4)[0], np.where(both.sum(0) > 4)[0]
    pad = 14
    box = [max(0, cols[0] - pad), max(0, rows[0] - pad), min(w, cols[-1] + pad), min(h, rows[-1] + pad)]
    for i, img in enumerate((one, moved), 1):
        img.crop(box).save(OUT / f"{name}-{i}.webp", quality=84, method=6)
    # The small one is square, with the man centred.
    end, side = moved.crop(box), max(box[2] - box[0], box[3] - box[1])
    square = Image.new("RGB", (side, side), (4, 2, 1)); square.paste(end, ((side - end.width) // 2, (side - end.height) // 2))
    square.resize((220, 220), Image.LANCZOS).save(OUT / f"{name}-s.webp", quality=82, method=6)
    print(f"{name:9} shift {dx:3},{dy:3}  diff {cost:5.1f}  box {box[2]-box[0]}x{box[3]-box[1]}  {sum((OUT / f'{name}-{i}.webp').stat().st_size for i in (1, 2)) // 1024} KB")
