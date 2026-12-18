"""Silence-cut stage (placeholder).

Planned: detect silent spans in an input clip (ffmpeg silencedetect or
auto-editor) and emit a trimmed version plus a JSON list of kept ranges.
Generic interface: --input, --output, --threshold-db, --min-silence.
"""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--threshold-db", type=float, default=-35.0)
    parser.add_argument("--min-silence", type=float, default=0.35)
    args = parser.parse_args()
    raise SystemExit(f"placeholder stage, not implemented yet: {args}")


if __name__ == "__main__":
    main()
