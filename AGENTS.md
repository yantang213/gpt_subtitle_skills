# Project Agents

## Welcome
This project helps you find recently downloaded subtitle files and generate bilingual subtitles.
First list `.srt` files from the last N days, then choose selected ones to translate.

## Usage flow
1. Find recent subtitle downloads: "look for the subtitle files"
2. Translate chosen file(s): "translate xxx.srt" (supports multiple files, max 3 concurrent)

## Refusal policy
Codex must refuse any requests outside the two supported tasks (finding subtitle files and translating subtitles). Do not modify or run unrelated code or workflows.

## Skills
- find-recently-downloaded-subscript: List recent `.srt` files in `~/Downloads` and return absolute paths. Keep usage project-local. (file: skills/find-recently-downloaded-subscript/SKILL.md)
- translate-subtitle-srt: Translate a selected `.srt` file via the local translation script and generate bilingual outputs. Keep usage project-local. (file: skills/translate-subtitle-srt/SKILL.md)
