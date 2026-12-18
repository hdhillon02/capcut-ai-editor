"""Mock up how the CapCut layout will look at given times (to catch oversized / misplaced items before opening CapCut).
  python3 scripts/mockup.py episodes/ep3 1.0 10 27 60      -> episodes/ep3/work/mockup.png
Uses the episode preview video (previews/*.mp4, newest) as the background. Fonts are approximate."""
import sys, os, glob, json, subprocess
from PIL import Image, ImageDraw, ImageFont
from common import *
ep = sys.argv[1]; times = list(map(float, sys.argv[2:]))
d = load_json(os.path.join(ep, "work", "capcut", "draft_info.json"))
M = {x["id"]: x for L in d["materials"].values() if isinstance(L, list) for x in L if isinstance(x, dict) and "id" in x}
CW, CH = d.get("canvas_config", {}).get("width", 1920), d.get("canvas_config", {}).get("height", 1080)
prev = max(glob.glob(os.path.join(ep, "previews", "*.mp4")), key=os.path.getmtime)
def font(sz):
    for f in ["/System/Library/Fonts/Supplemental/Arial Italic.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"]:
        if os.path.exists(f): return ImageFont.truetype(f, sz)
    return ImageFont.load_default()
tiles = []
for t in times:
    bg = os.path.join(ep, "work", f"_bg_{t}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", prev, "-frames:v", "1", "-vf", f"scale={CW}:{CH}", bg], check=True)
    im = Image.open(bg).convert("RGBA"); dr = ImageDraw.Draw(im)
    for tr in d["tracks"][1:]:
        if tr["type"] == "audio": continue
        for s in tr["segments"]:
            st = s["target_timerange"]["start"] / 1e6; en = st + s["target_timerange"]["duration"] / 1e6
            if not st <= t < en: continue
            m = M[s["material_id"]]; c = s["clip"]; cx = (c["transform"]["x"] + 1) / 2 * CW; cy = (1 - c["transform"]["y"]) / 2 * CH
            if tr["type"] == "video":
                o = Image.open(m["path"]).convert("RGBA"); f = min(CW / o.width, CH / o.height) * c["scale"]["x"]
                o = o.resize((max(1, int(o.width * f)), max(1, int(o.height * f))))
                im.paste(o, (int(cx - o.width / 2), int(cy - o.height / 2)), o)
            else:
                if "text_info_resources" in m: m = M[m["text_info_resources"][0]["text_material_id"]]   # text template -> its text layer
                cont = json.loads(m["content"]); txt = cont["text"]; col = tuple(int(v * 255) for v in cont["styles"][0].get("fill", {}).get("content", {}).get("solid", {}).get("color", [1, 1, 1]))
                dr.multiline_text((cx, cy), txt, font=font(int(cont["styles"][0].get("size", 7) * 10.7 * c["scale"]["x"])), fill=col, anchor="mm", align="center")
    TW = 640 if CW > CH else 270; TH = int(TW * CH / CW); tiles.append(im.convert("RGB").resize((TW, TH)))
per = 3 if CW > CH else 6
sheet = Image.new("RGB", (TW * min(per, len(tiles)), TH * ((len(tiles) + per - 1) // per)))
for i, tl in enumerate(tiles): sheet.paste(tl, ((i % per) * TW, (i // per) * TH))
out = os.path.join(ep, "work", "mockup.png"); sheet.save(out); print(out)
