#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 1 ]; then
  echo "Usage: scripts/translate_srt.sh <input_srt_path> [more_paths...]" >&2
  exit 1
fi

max_concurrent=3
pids=()

for input_srt in "$@"; do
  python "translation_script/srt_format_check.py" "$input_srt"
done

for input_srt in "$@"; do
  while [ "$(jobs -pr | wc -l | tr -d ' ')" -ge "$max_concurrent" ]; do
    sleep 0.2
  done
  python "translation_script/run_translation.py" "$input_srt" &
  pids+=("$!")
done

for pid in "${pids[@]}"; do
  wait "$pid"
done
