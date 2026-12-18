"""Transcribe raw footage into numbered speech segments (finds every take).
Usage: python3 scripts/transcribe.py episodes/ep3
Reads the single video in episodes/ep3/raw/, writes work/audio.wav and work/segments.json."""
import sys, os, glob, numpy as np
from common import *
ep = sys.argv[1]; work = os.path.join(ep, "work"); os.makedirs(work, exist_ok=True)
vids = [f for f in glob.glob(os.path.join(ep, "raw", "*")) if f.lower().endswith((".mov", ".mp4"))]
assert len(vids) == 1, f"expected one video in raw/, found {vids}"
wav = os.path.join(work, "audio.wav")
if not os.path.exists(wav): extract_audio(vids[0], wav)
import sherpa_onnx
cfg = sherpa_onnx.VadModelConfig(); cfg.silero_vad.model = VAD
cfg.silero_vad.min_silence_duration = 0.35; cfg.silero_vad.min_speech_duration = 0.2
cfg.silero_vad.max_speech_duration = 20; cfg.sample_rate = SR
vad = sherpa_onnx.VoiceActivityDetector(cfg, buffer_size_in_seconds=600)
a = load_audio(wav); out = []
def drain():
    while not vad.empty():
        s = vad.front; st = s.start / SR; en = st + len(s.samples) / SR
        out.append({"s": round(st, 2), "e": round(en, 2), "t": transcribe_span(a, st, en)})
        print(f"[{st:7.2f}-{en:7.2f}] {out[-1]['t']}", flush=True); vad.pop()
w = cfg.silero_vad.window_size
for i in range(0, len(a), w): vad.accept_waveform(a[i:i+w]); drain()
vad.flush(); drain()
save_json({"video": os.path.abspath(vids[0]), "segments": out}, os.path.join(work, "segments.json"))
