#!/bin/bash
# One-time setup on the Mac: ffmpeg, Python packages, speech models.
set -e
cd "$(dirname "$0")/.."
command -v ffmpeg >/dev/null || { echo "ffmpeg missing -> brew install ffmpeg"; exit 1; }
python3 -m pip install --user -q -r requirements.txt
mkdir -p models && cd models
[ -f silero_vad.onnx ] || curl -fsSLO https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/silero_vad.onnx
if [ ! -d sherpa-onnx-whisper-small.en ]; then
  curl -fsSLO https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-small.en.tar.bz2
  tar xjf sherpa-onnx-whisper-small.en.tar.bz2 && rm sherpa-onnx-whisper-small.en.tar.bz2
fi
echo "setup ok"
