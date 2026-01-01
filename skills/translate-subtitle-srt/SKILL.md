---
name: translate-subtitle-srt
description: Translate a .srt subtitle file by running the local translation script (translation_script/run_translation.py) and generate bilingual outputs. Use when the user wants to translate an .srt file via the existing OpenRouter-based script. Keep usage project-local (do not install globally).
---

# Translate Subtitle SRT

Use the bundled wrapper script to translate one or more `.srt` files with the existing translation script.

## Quick use

- Run `scripts/translate_srt.sh <input_srt_path> [more_paths...]` to translate one or more files (max 3 concurrent).
- The script calls `translation_script/run_translation.py` and relies on its defaults.
- Keep the skill project-local; do not install to `$CODEX_HOME/skills`.
