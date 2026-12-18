"""Build caption chunks timed to speech.
Needs episodes/epN/script.json: {"<piece index>": "exact corrected words for that piece", ...}
(start from the transcript, fix names like Grok Bot / Notion). Writes captions.json: [[start, end, text], ...] on the edited timeline."""
import sys, os, re, numpy as np
from common import *
ep = sys.argv[1]
a = load_audio(os.path.join(ep, "work", "audio.wav"))
cuts = load_json(os.path.join(ep, "cuts.json")); script = load_json(os.path.join(ep, "script.json"))
def syl(w):
    w = re.sub(r"[^a-z]", "", w.lower()) or "x"; n = len(re.findall(r"[aeiouy]+", w))
    if w.endswith("e") and n > 1: n -= 1
    return max(1, n) + 0.3
caps, t0, H = [], 0.0, 0.01
for i, (s, e, n) in enumerate(cuts):
    s2 = snap(s); dur = snap(e - s2); words = script[str(i)].split()
    db = np.array(envelope(a, s2, s2 + dur, H)); voiced = db > max(db.max() - 32, -45)
    cum = np.cumsum(voiced) / max(voiced.sum(), 1)
    wts = np.array([syl(x) for x in words]); cw = np.concatenate([[0], np.cumsum(wts) / wts.sum()])
    at = lambda f: min(int(np.searchsorted(cum, f)) * H, dur)
    chunk = []
    def flush():
        if chunk:
            txt = re.sub(r"[.,!?]$", "", " ".join(x[0] for x in chunk))
            caps.append([t0 + chunk[0][1], t0 + chunk[-1][2], txt]); chunk.clear()
    for j, w in enumerate(words):
        chunk.append((w, at(cw[j]), at(cw[j+1])))
        if w[-1] in ".,!?" or len(chunk) >= 4 or len(" ".join(x[0] for x in chunk)) >= 15: flush()
    flush(); t0 += dur
for k in range(len(caps) - 1):
    if caps[k+1][0] - caps[k][1] < 0.4: caps[k][1] = caps[k+1][0]
caps = [[round(snap(c[0]), 4), round(snap(c[1]), 4), c[2]] for c in caps]
caps = [c for c in caps if c[1] > c[0]]
save_json(caps, os.path.join(ep, "captions.json")); print(len(caps), "captions")
