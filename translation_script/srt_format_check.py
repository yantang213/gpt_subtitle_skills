#!/usr/bin/env python3
import argparse
import re
import sys


TIMESTAMP_RE = re.compile(r"^\d{2}:\d{2}:\d{2},\d{3} --> \d{2}:\d{2}:\d{2},\d{3}$")


def format_error(message, line_no=None):
    if line_no is not None:
        print(f"Format error (line {line_no}): {message}", file=sys.stderr)
    else:
        print(f"Format error: {message}", file=sys.stderr)
    return 1


def check_srt(lines):
    if not lines or all(line.strip() == "" for line in lines):
        return format_error("file is empty or contains no subtitle entries")

    i = 0
    n = len(lines)
    expected_index = 1

    while i < n:
        if lines[i].strip() == "":
            if all(line.strip() == "" for line in lines[i:]):
                return 0
            return format_error("unexpected blank line where subtitle index is expected", i + 1)

        index_line = lines[i].strip()
        if not index_line.isdigit():
            return format_error("subtitle index must be an integer", i + 1)

        i += 1
        if i >= n:
            return format_error("missing timestamp line after index", i)
        if lines[i].strip() == "":
            return format_error("missing timestamp line after index", i + 1)
        if not TIMESTAMP_RE.match(lines[i].strip()):
            return format_error("invalid timestamp format; expected HH:MM:SS,mmm --> HH:MM:SS,mmm", i + 1)

        i += 1
        if i >= n:
            return format_error("missing subtitle text after timestamp", i)
        if lines[i].strip() == "":
            return format_error("missing subtitle text after timestamp (blank line found)", i + 1)

        while i < n and lines[i].strip() != "":
            i += 1

        if i < n:
            while i < n and lines[i].strip() == "":
                i += 1

        expected_index += 1

    return 0


def main():
    parser = argparse.ArgumentParser(description="Validate SRT subtitle format.")
    parser.add_argument("srt_path", help="Path to the .srt file to validate")
    args = parser.parse_args()

    try:
        with open(args.srt_path, "r", encoding="utf-8-sig") as f:
            lines = f.read().splitlines()
    except FileNotFoundError:
        print(f"Format error: file not found: {args.srt_path}", file=sys.stderr)
        return 1
    except OSError as exc:
        print(f"Format error: failed to read file: {exc}", file=sys.stderr)
        return 1

    return check_srt(lines)


if __name__ == "__main__":
    sys.exit(main())
