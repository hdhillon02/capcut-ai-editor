"""Render a review preview with a running clock (source fps, matches the footage -> lip sync stays right).
  python3 scripts/preview.py episodes/ep3 [name]   -> episodes/ep3/previews/<name>.mp4
Renders each piece separately (low memory), then joins."""
import sys, os, subprocess, glob
from common import *
ep = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 else "preview"
video = load_json(os.path.join(ep, "work", "segments.json"))["video"]
cuts = load_json(os.path.join(ep, "cuts.json"))
rate = subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=r_frame_rate","-of","csv=p=0",video],capture_output=True,text=True).stdout.strip()  # keep source fps
pdir = os.path.join(ep, "work", "parts_" + name); os.makedirs(pdir, exist_ok=True)
for f in glob.glob(os.path.join(pdir, "*.mp4")): os.remove(f)
for i, (s, e, n) in enumerate(cuts):
    s = snap(s); d = snap(e - s)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{s:.4f}", "-i", video, "-t", f"{d:.4f}",
        "-vf", "scale=1280:720", "-r", rate, "-af", f"afade=t=in:d=0.015,afade=t=out:st={max(d-0.025,0):.3f}:d=0.025",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
        os.path.join(pdir, f"p{i:03d}.mp4")], check=True)
with open(os.path.join(pdir, "list.txt"), "w") as f:
    for i in range(len(cuts)): f.write(f"file 'p{i:03d}.mp4'\n")
os.makedirs(os.path.join(ep, "previews"), exist_ok=True)
out = os.path.join(ep, "previews", name + ".mp4")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", os.path.join(pdir, "list.txt"),
    "-vf", "drawtext=text='%{pts\\:hms}':x=20:y=20:fontsize=32:fontcolor=white:box=1:boxcolor=black@0.6:boxborderw=8",
    "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-c:a", "aac", "-b:a", "160k", out], check=True)
print(out)
