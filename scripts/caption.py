"""Caption stage (placeholder).

Planned: transcribe an input clip with word timestamps
(faster-whisper) and burn centered word-by-word captions.
Generic interface: --input, --output, --language, --model.
"""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--language", default="en")
    parser.add_argument("--model", default="tiny")
    args = parser.parse_args()
    raise SystemExit(f"placeholder stage, not implemented yet: {args}")


if __name__ == "__main__":
    main()
