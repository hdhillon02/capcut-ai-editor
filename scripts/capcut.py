"""Build a CapCut project for an episode from cuts.json + captions.json + plan.json, in a series style.

  python3 scripts/capcut.py episodes/ep3            -> builds episodes/ep3/work/capcut/draft_info.json (dry run)
  python3 scripts/capcut.py episodes/ep3 --write    -> writes/updates the project in CapCut (CapCut must be QUIT)
  python3 scripts/capcut.py episodes/ep3 --write --cut-only   -> main video only (for reviewing the cut)

How it works: every segment is cloned from the style's template project (a finished episode), so fonts,
animations, caption style and sound effects match exactly; only timing, text, images and positions change.
"""
import sys, os, json, uuid, copy, time, shutil, subprocess, glob
from common import *

ep = os.path.abspath(sys.argv[1]); WRITE = "--write" in sys.argv; CUT_ONLY = "--cut-only" in sys.argv
plan = load_json(os.path.join(ep, "plan.json"))
SDIR = os.path.join(ROOT, "styles", plan["style"]); style = load_json(os.path.join(SDIR, "style.json"))
tpl = load_json(os.path.join(SDIR, style["template_draft"])); R = style["roles"]
U = lambda: str(uuid.uuid4()).upper()
absp = lambda p: p if p.startswith("/") else os.path.join(ep, p)

# ---------- template lookup ----------
byid = {}
for k, L in tpl["materials"].items():
    if isinstance(L, list):
        for x in L:
            if isinstance(x, dict) and "id" in x: byid[x["id"]] = (k, x)
def role_seg(r): return tpl["tracks"][r["track"]]["segments"][r["seg"]]
def role_track(r): return tpl["tracks"][r["track"]]

d = copy.deepcopy(tpl)
M = {k: ([] if isinstance(v, list) else v) for k, v in tpl["materials"].items()}
d["materials"] = M

def clone(seg_tpl, start, dur, upd=None, clip=None, keep_source=False):
    sg = copy.deepcopy(seg_tpl); sg["id"] = U()
    k, mat = byid[seg_tpl["material_id"]]; nm = copy.deepcopy(mat); nm["id"] = U()
    if k == "text_templates":
        # a CapCut text template (e.g. "Christmas EN Simple Title") points at its own text layers by id
        for j, res in enumerate(nm.get("text_info_resources", [])):
            tk, tm = byid[res["text_material_id"]]; ntm = copy.deepcopy(tm); ntm["id"] = U()
            if upd and j == 0: upd(ntm)          # the first text layer holds the visible words
            M.setdefault(tk, []).append(ntm); res["text_material_id"] = ntm["id"]; res["id"] = U(); rr = []
            for r in res.get("extra_material_refs", []):
                kk, x = byid[r]; c = copy.deepcopy(x); c["id"] = U(); M.setdefault(kk, []).append(c); rr.append(c["id"])
            res["extra_material_refs"] = rr
        upd = None
    if upd: upd(nm)
    M.setdefault(k, []).append(nm); sg["material_id"] = nm["id"]; refs = []
    for r in seg_tpl["extra_material_refs"]:
        kk, x = byid[r]; c = copy.deepcopy(x); c["id"] = U(); M.setdefault(kk, []).append(c); refs.append(c["id"])
    sg["extra_material_refs"] = refs; sg["keyframe_refs"] = []; sg["common_keyframes"] = []
    sg["target_timerange"] = {"start": us(start), "duration": dur}
    if not keep_source and sg.get("source_timerange") is not None: sg["source_timerange"] = {"start": 0, "duration": dur}
    if clip:
        sg["clip"]["scale"] = {"x": clip[0], "y": clip[0]}; sg["clip"]["transform"] = {"x": clip[1], "y": clip[2]}
        if sg.get("uniform_scale"): sg["uniform_scale"]["value"] = clip[0]
    return sg

def new_track(r, segs):
    t = copy.deepcopy({k: v for k, v in role_track(r).items() if k != "segments"}); t["id"] = U(); t["segments"] = segs; return t

CW, CH = tpl.get("canvas_config", {}).get("width", 1920), tpl.get("canvas_config", {}).get("height", 1080)
def fit_scale(path, width_frac):
    """CapCut scale so the image is width_frac of the canvas width."""
    from PIL import Image
    w, h = Image.open(absp(path)).size; f = min(CW / w, CH / h); return round(width_frac * CW / (w * f), 4)

def photo(path):
    from PIL import Image
    p = absp(path); w, h = Image.open(p).size
    def f(nm): nm.update({"path": p, "material_name": os.path.basename(p), "width": w, "height": h, "type": "photo",
                          "duration": 10800000000, "local_material_id": str(uuid.uuid4())})
    return f

def text(txt):
    def f(nm):
        c = json.loads(nm["content"]); c["text"] = txt
        for s in c["styles"]: s["range"] = [0, len(txt.encode("utf-16-le")) // 2]
        nm["content"] = json.dumps(c, ensure_ascii=False)
        for k in ("words", "current_words"):
            if isinstance(nm.get(k), dict): nm[k] = {kk: [] for kk in nm[k]}
        if "recognize_text" in nm: nm["recognize_text"] = ""
    return f

# ---------- main video ----------
video = load_json(os.path.join(ep, "work", "segments.json"))["video"]
vi = load_json(os.path.join(ep, "work", "segments.json")).get("video_info")  # optional {width,height,duration}: skips ffprobe
if vi: vw, vh, vdur = vi["width"], vi["height"], int(vi["duration"] * 1e6)
else:
    probe = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
            "stream=width,height:format=duration", "-of", "json", video], capture_output=True, text=True).stdout)
    vw, vh = probe["streams"][0]["width"], probe["streams"][0]["height"]; vdur = int(float(probe["format"]["duration"]) * 1e6)
local_id = str(uuid.uuid4())
def vid(nm): nm.update({"path": video, "material_name": os.path.basename(video), "width": vw, "height": vh,
                        "duration": vdur, "local_material_id": local_id})
main, t = [], 0
for s, e, n in load_json(os.path.join(ep, "cuts.json")):
    s2 = snap(s); dur = us(e - s2)
    sg = clone(role_seg(R["main_video"]), 0, dur, vid)
    sg["source_timerange"] = {"start": us(s2), "duration": dur}; sg["target_timerange"] = {"start": t, "duration": dur}
    main.append(sg); t += dur
TOTAL = t
tracks = [new_track(R["main_video"], main)]

if not CUT_ONLY and "white_panel" in R:
    # white panel
    wp = os.path.join(ep, "framed", "white_panel.png")   # kept next to the other panel images so CapCut links them together
    if not os.path.exists(wp): os.makedirs(os.path.dirname(wp), exist_ok=True); shutil.copy(os.path.join(SDIR, "white_panel.png"), wp)
    for r in R["white_panel"]:
        tracks.append(new_track(r, [clone(role_seg(r), 0, TOTAL, photo(wp))]))
if not CUT_ONLY:
    # captions
    caps = load_json(os.path.join(ep, "captions.json"))
    tracks.append(new_track(R["caption"], [clone(role_seg(R["caption"]), c[0], us(c[1]) - us(c[0]), text(c[2]), R["caption"]["clip"]) for c in caps]))
    # panel images
    segs = []
    for p in plan.get("panel", []):
        role = R["panel_raw"] if p.get("clip") and not p.get("framed", True) else R["panel_image"]
        segs.append(clone(role_seg(role), p["start"], us(p["end"]) - us(p["start"]), photo(p["image"]), p.get("clip") or R["panel_image"]["clip"]))
    if segs: tracks.append(new_track(R["panel_image"], segs))
    # top icons
    ti = plan.get("top_icons")
    if ti:
        for side in ("left", "right"):
            if ti.get(side):
                r = R["top_" + side]
                tracks.append(new_track(r, [clone(role_seg(r), ti["start"], us(ti["end"]) - us(ti["start"]), photo(ti[side]), ti.get(side + "_clip") or r["clip"])]))
    # title + part (Grok Bot style)
    if "title" in R and "part_label" in plan:
        r = R["title"]; tracks.append(new_track(r, [clone(role_seg(r), r["start"], us(r["end"]) - us(r["start"]), text(plan.get("title", r["text"])))]))
        r = R["part"]; tracks.append(new_track(r, [clone(role_seg(r), r["start"], us(r["end"]) - us(r["start"]), text(plan["part_label"]))]))
    # generic image layers: {"role", "start", "end", "image", "clip" or "width_frac"+"y", "layer"}; one track per layer
    layers = {}
    for im in plan.get("images", []):
        r = R[im.get("role", "image")]; end = TOTAL if im["end"] == "end" else us(im["end"])
        clip = im.get("clip") or [fit_scale(im["image"], im.get("width_frac", 0.6)), im.get("x", 0.0), im.get("y", r.get("clip", [0, 0, -0.3])[2])]
        layers.setdefault(im.get("layer", 0), []).append((r, clone(role_seg(r), im["start"], end - us(im["start"]), photo(im["image"]), clip)))
    for lay in sorted(layers):
        segs = sorted([x[1] for x in layers[lay]], key=lambda x: x["target_timerange"]["start"])
        tracks.append(new_track(layers[lay][0][0], segs))
    # generic text layers (plain text or CapCut text templates): {"role", "start", "end", "text", "clip"?, "layer"}
    tl = {}
    for tx in plan.get("texts", []):
        r = R[tx["role"]]; end = TOTAL if tx["end"] == "end" else us(tx["end"])
        tl.setdefault((tx["role"], tx.get("layer", 0)), []).append((r, clone(role_seg(r), tx["start"], end - us(tx["start"]), text(tx["text"]), tx.get("clip") or r.get("clip"))))
    for key in sorted(tl):
        tracks.append(new_track(tl[key][0][0], sorted([x[1] for x in tl[key]], key=lambda x: x["target_timerange"]["start"])))
    # sfx
    au = []
    for at, kind in plan.get("sfx", []):
        st = role_seg(R["sfx"][kind]); sg = clone(st, at, st["target_timerange"]["duration"], keep_source=True); au.append(sg)
    if au: tracks.append(new_track(next(iter(R["sfx"].values())), au))
    # extra panel layers (CTA etc.) above everything
    ex = [clone(role_seg(R["panel_image"]), p["start"], (TOTAL if p["end"] == "end" else us(p["end"])) - us(p["start"]), photo(p["image"]), p["clip"]) for p in plan.get("overlay", [])]
    if ex: tracks.append(new_track(R["panel_image"], ex))
    bt = [clone(role_seg(R["big_text"]), b["start"], (TOTAL if b["end"] == "end" else us(b["end"])) - us(b["start"]), text(b["text"]), b["clip"]) for b in plan.get("big_text", [])]
    if bt: tracks.append(new_track(R["big_text"], bt))

d["tracks"] = tracks; d["duration"] = TOTAL
if isinstance(d.get("extra_info"), dict): d["extra_info"]["subtitle_fragment_info_list"] = []
out_dir = os.path.join(ep, "work", "capcut"); os.makedirs(out_dir, exist_ok=True)
save_json(d, os.path.join(out_dir, "draft_info.json"), compact=True)
print(f"built {plan['project_name']}: {TOTAL/1e6:.2f}s, tracks {[(x['type'], len(x['segments'])) for x in tracks]}")

# ---------- write into CapCut ----------
if WRITE:
    if subprocess.run(["pgrep", "-x", "CapCut"], capture_output=True).returncode == 0:
        sys.exit("CapCut is open. Quit it (Cmd+Q) first, or it will overwrite these changes.")
    proj = os.path.join(CAPCUT_DRAFTS, plan["project_name"]); tl = style["template_timeline_id"]
    bk = os.path.join(ep, "work", "backups", time.strftime("%Y%m%d-%H%M%S")); now = int(time.time() * 1e6)
    if os.path.exists(proj):
        os.makedirs(bk, exist_ok=True); shutil.copy(os.path.join(proj, "draft_info.json"), bk)
        meta = load_json(os.path.join(proj, "draft_meta_info.json"))
    else:
        shutil.copytree(os.path.join(SDIR, "project_skeleton"), proj)
        meta = load_json(os.path.join(SDIR, "template_draft_meta_info.json")); meta["draft_id"] = U()
        p = load_json(os.path.join(SDIR, "template_project.json")); p["id"] = U(); p["create_time"] = p["update_time"] = now
        save_json(p, os.path.join(proj, "Timelines", "project.json"), compact=True)
        meta["tm_draft_create"] = now
    meta.update({"draft_fold_path": proj, "draft_name": plan["project_name"], "draft_root_path": CAPCUT_DRAFTS,
                 "tm_duration": TOTAL, "tm_draft_modified": now})
    for g in meta["draft_materials"]:
        if g["type"] == 0 and g["value"]:
            g["value"] = [dict(g["value"][0], duration=vdur, extra_info=os.path.basename(video), file_Path=video, id=local_id,
                               width=vw, height=vh, roughcut_time_range={"duration": vdur, "start": 0})]
    save_json(meta, os.path.join(proj, "draft_meta_info.json"), compact=True)
    for target in [os.path.join(proj, "draft_info.json"), os.path.join(proj, "Timelines", tl, "draft_info.json"),
                   os.path.join(proj, "template-2.tmp"), os.path.join(proj, "Timelines", tl, "template-2.tmp")]:
        if os.path.exists(os.path.dirname(target)) and (target.endswith(".json") or os.path.exists(target)):
            save_json(d, target, compact=True)
    # register in CapCut's project list
    rp = os.path.join(CAPCUT_DRAFTS, "root_meta_info.json"); root = load_json(rp)
    os.makedirs(bk, exist_ok=True); shutil.copy(rp, bk)
    entry = next((x for x in root["all_draft_store"] if x["draft_fold_path"] == proj), None)
    if entry is None:
        entry = load_json(os.path.join(SDIR, "template_root_entry.json")); root["all_draft_store"].insert(0, entry)
        entry["tm_draft_create"] = now
    entry.update({"draft_cover": proj + "/draft_cover.jpg", "draft_fold_path": proj, "draft_id": meta["draft_id"],
                  "draft_json_file": proj + "/draft_info.json", "draft_name": plan["project_name"],
                  "draft_root_path": CAPCUT_DRAFTS, "tm_duration": TOTAL, "tm_draft_modified": now})
    save_json(root, rp, compact=True)
    print("written to", proj, "| backup in", bk)
