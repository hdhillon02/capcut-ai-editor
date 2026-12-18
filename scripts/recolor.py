"""Recolor a bot's accent color in a screenshot (e.g. brown -> Dory blue).
  python3 scripts/recolor.py in.png out.png --from 12 40 --to 222 [--region y0 y1 x0 x1]
Hues in degrees. --region limits the change to one box (e.g. only one avatar in a list of bots)."""
import sys, argparse, numpy as np
from PIL import Image
import matplotlib.colors as mc
p = argparse.ArgumentParser(); p.add_argument("src"); p.add_argument("dst")
p.add_argument("--from", dest="hf", nargs=2, type=float, default=[12, 40]); p.add_argument("--to", type=float, default=222)
p.add_argument("--region", nargs=4, type=int)
o = p.parse_args()
im = Image.open(o.src); has_a = im.mode == "RGBA"; im = im.convert("RGBA"); arr = np.array(im)
h = mc.rgb_to_hsv(arr[..., :3] / 255.); H, S, V = h[..., 0] * 360, h[..., 1], h[..., 2]
m = (H > o.hf[0]) & (H < o.hf[1]) & (S > 0.18) & (V > 0.12)
if o.region:
    r = np.zeros_like(m); y0, y1, x0, x1 = o.region; r[y0:y1, x0:x1] = True; m &= r
h[..., 0] = np.where(m, o.to / 360, h[..., 0]); h[..., 1] = np.where(m, np.clip(S * 1.35, 0, .85), S)
h[..., 2] = np.where(m, np.clip(V * 1.3, 0, 1), V)
arr[..., :3] = (mc.hsv_to_rgb(h) * 255).round().astype(np.uint8)
Image.fromarray(arr, "RGBA" if has_a else "RGBA").convert("RGBA" if has_a else "RGB").save(o.dst)
print(o.dst, int(m.sum()), "pixels recolored")
