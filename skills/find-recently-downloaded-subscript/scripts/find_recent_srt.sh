#!/usr/bin/env bash
set -euo pipefail

# List recent .srt files in Downloads within the last N days.
dir="$HOME/Downloads"
days="${1:-7}"

dir="$(cd "$dir" && pwd)"
find "$dir" -type f -name "*.srt" -mtime "-$days" -print0 \
  | xargs -0 stat -f "%SB\t%N" -t "%Y-%m-%d %H:%M:%S" \
  | sort -r
