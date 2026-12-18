"""Find exact word boundaries.
  python3 scripts/probe.py episodes/ep3 text 40.5 43.3      -> transcript of that span
  python3 scripts/probe.py episodes/ep3 env 255.1 255.5     -> loudness every 10 ms (dips = gaps between words)
  python3 scripts/probe.py episodes/ep3 ends 253.9 255.2 255.3 255.4   -> transcript ending at each time"""
import sys, os
from common import *
ep, mode = sys.argv[1], sys.argv[2]; nums = list(map(float, sys.argv[3:]))
a = load_audio(os.path.join(ep, "work", "audio.wav"))
if mode == "text": print(transcribe_span(a, nums[0], nums[1]))
elif mode == "env": print(" ".join(f"{nums[0]+i*0.01:.2f}:{v:.0f}" for i, v in enumerate(envelope(a, nums[0], nums[1]))))
elif mode == "ends":
    for e in nums[1:]: print(e, transcribe_span(a, nums[0], e))
elif mode == "starts":
    for s in nums[:-1]: print(s, transcribe_span(a, s, nums[-1]))
