"""Shared helpers for the CapCut episode pipeline."""
import os, json, subprocess
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.path.join(ROOT, "models")
WHISPER = os.path.join(MODELS, "sherpa-onnx-whisper-small.en", "small.en-")
VAD = os.path.join(MODELS, "silero_vad.onnx")
CAPCUT_DRAFTS = os.path.expanduser("~/Movies/CapCut/User Data/Projects/com.lveditor.draft")
SR = 16000
FPS = 30  # CapCut timeline fps used by this series

def us(t):
    """Seconds -> CapCut microseconds, snapped to the 30 fps frame grid."""
    return int(round(round(t * FPS) * 1e6 / FPS))

def snap(t):
    return round(t * FPS) / FPS

def load_json(p):
    with open(p) as f: return json.load(f)

def save_json(obj, p, compact=False):
    with open(p, "w") as f:
        if compact: json.dump(obj, f, ensure_ascii=False, separators=(",", ":"))
        else: json.dump(obj, f, ensure_ascii=False, indent=1)

def extract_audio(video, wav):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-ar", str(SR), "-ac", "1", wav], check=True)

_rec = None
def recognizer():
    global _rec
    if _rec is None:
        import sherpa_onnx
        _rec = sherpa_onnx.OfflineRecognizer.from_whisper(
            encoder=WHISPER + "encoder.int8.onnx", decoder=WHISPER + "decoder.int8.onnx",
            tokens=WHISPER + "tokens.txt", language="en", task="transcribe")
    return _rec

def load_audio(wav):
    import soundfile as sf
    a, sr = sf.read(wav, dtype="float32"); assert sr == SR, sr
    return a

def transcribe_span(a, s, e, pad_silence=True):
    """Transcribe audio[s:e] (seconds). Pads silence so the last word isn't dropped."""
    import numpy as np
    x = a[int(s * SR):int(e * SR)]
    if pad_silence: x = np.concatenate([x, np.zeros(SR // 3, dtype="float32")])
    r = recognizer().create_stream(); r.accept_waveform(SR, x); recognizer().decode_stream(r)
    return r.result.text.strip()

def envelope(a, s, e, hop=0.01):
    """dB loudness every `hop` seconds between s and e."""
    import numpy as np
    seg = a[int(s * SR):int(e * SR)]; w = int(hop * SR)
    return [20 * np.log10(np.sqrt(np.mean(seg[i*w:(i+1)*w] ** 2)) + 1e-9) for i in range(len(seg) // w)]
