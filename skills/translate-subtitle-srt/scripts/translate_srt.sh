#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: scripts/translate_srt.sh <input_srt_path>" >&2
  exit 1
fi

input_srt="$1"

python "translation_script/run_translation.py" "$input_srt"
