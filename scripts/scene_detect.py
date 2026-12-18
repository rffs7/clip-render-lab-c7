"""Scene-detect stage (placeholder).

Planned: list scene cuts / shot boundaries of an input clip
(PySceneDetect or ffmpeg scene filter) as JSON timestamps.
Generic interface: --input, --threshold, --output-json.
"""

import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True)
    parser.add_argument("--threshold", type=float, default=0.4)
    parser.add_argument("--output-json", required=True)
    args = parser.parse_args()
    raise SystemExit(f"placeholder stage, not implemented yet: {args}")


if __name__ == "__main__":
    main()
