"""Face-score stage (placeholder).

Planned: sample frames from an input clip, detect faces and score
expression intensity per second (MediaPipe), emitting JSON so editors
can find reaction peaks. Generic interface: --input, --fps,
--output-json.
"""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--fps", type=float, default=2.0)
    parser.add_argument("--output-json", required=True)
    args = parser.parse_args()
    raise SystemExit(f"placeholder stage, not implemented yet: {args}")


if __name__ == "__main__":
    main()
