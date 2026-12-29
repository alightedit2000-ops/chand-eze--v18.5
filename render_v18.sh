#!/bin/sh
set -eu
HERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
BLENDER="${BLENDER:-blender}"
if ! command -v "$BLENDER" >/dev/null 2>&1; then
  echo "ERROR: Blender 3.6+ tidak ditemukan. Install Blender lalu set BLENDER=/path/to/blender." >&2
  exit 127
fi
if [ "$#" -lt 3 ]; then
  echo "Usage: $0 episode_v5_4.json voice.wav output.mp4 [audio_offset_sec]" >&2
  exit 2
fi
JSON="$1"; WAV="$2"; OUT="$3"; OFFSET="${4:-125}"
"$BLENDER" -b --python "$HERE/scripts/blender_renderer_v18.py" -- --json "$JSON" --audio "$WAV" --out "$OUT" --resolution 1080x1920 --fps 60 --audio-offset "$OFFSET"
