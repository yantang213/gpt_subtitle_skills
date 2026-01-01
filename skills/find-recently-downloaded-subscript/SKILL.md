---
name: find-recently-downloaded-subscript
description: Find recently downloaded subtitle files (.srt) in the user's Downloads folder within the last 7 days and return absolute paths. Use when the user asks to list recent downloads or subtitle files. Keep usage project-local (do not install globally).
---

# Find Recently Downloaded Subscript

Use the bundled script to list `.srt` files downloaded within the last 7 days.

## Quick use

- Run `scripts/find_recent_srt.sh` with no arguments to scan `~/Downloads` and return creation time plus absolute paths.
- If the user specifies a day window, pass it as the only argument: `scripts/find_recent_srt.sh <days>`.
- Return absolute paths only; do not include non-`.srt` files.
- Keep the skill project-local; do not install to `$CODEX_HOME/skills`.
