"""ValleyTools: small UTF-8 text statistics CLI."""

import argparse
import json
from pathlib import Path


def summarize(text):
    """Count logical lines, whitespace-separated words, and Unicode characters."""
    return {
        "lines": len(text.splitlines()),
        "words": len(text.split()),
        "characters": len(text),
    }


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Count lines, words, and characters in a UTF-8 file."
    )
    parser.add_argument("file", type=Path, help="UTF-8 text file")
    args = parser.parse_args(argv)

    try:
        text = args.file.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError, ValueError) as exc:
        parser.error(f"cannot read {args.file}: {exc}")

    print(json.dumps(summarize(text), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
