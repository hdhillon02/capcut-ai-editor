"""Turn chosen takes into tight cut points.
Input episodes/epN/takes.json: [[start, end, "label", post_pad_optional], ...]  (rough source times, one per kept line)
Trims leading/trailing silence by loudness, shortens pauses inside a take, keeps tiny pads.
Output episodes/epN/cuts.json: [[start, end, label], ...]"""
import sys, os, numpy as np
from common import *
ep = sys.argv[1]
a = load_audio(os.path.join(ep, "work", "audio.wav"))
H, MAXGAP, KEEP, PRE, POST = 0.01, 0.28, 0.12, 0.05, 0.08
out = []
for row in load_json(os.path.join(ep, "takes.json")):
    s, e, n = row[:3]; post = row[3] if len(row) > 3 else POST
    db = np.array(envelope(a, s, e, H))
    voiced = np.convolve(db > max(db.max() - 34, -45), np.ones(3), "same") > 0
    idx = np.where(voiced)[0]
    if not len(idx): continue
    runs, st, pv = [], idx[0], idx[0]
    for i in idx[1:]:
        if (i - pv) * H > MAXGAP: runs.append((st, pv)); st = i
        pv = i
    runs.append((st, pv))
    for k, (r0, r1) in enumerate(runs):
        t0 = s + r0 * H - (PRE if k == 0 else KEEP / 2)
        t1 = s + (r1 + 1) * H + (post if k == len(runs) - 1 else KEEP / 2)
        out.append([round(max(t0, s), 3), round(min(t1, e), 3), n])
save_json(out, os.path.join(ep, "cuts.json"))
print(f"{len(out)} pieces, {sum(b-a_ for a_,b,_ in out):.1f}s")
for c in out: print(c)
