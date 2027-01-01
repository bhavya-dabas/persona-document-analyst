"""Command line: python -m persona_analyst <request.json> [--pdfs <folder>]"""

import argparse
import json
import sys
from pathlib import Path

from . import analyse


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="persona-analyst", description="Rank PDF sections for a reader and their job."
    )
    parser.add_argument("request", type=Path, help="JSON file with documents, persona and job")
    parser.add_argument(
        "--pdfs", type=Path, help="folder with the PDFs (default: pdfs/ beside the request)"
    )
    parser.add_argument("--top", type=int, default=5, help="number of sections (default: 5)")
    parser.add_argument("-o", "--output", type=Path, help="write the JSON here")
    args = parser.parse_args(argv)

    try:
        request = json.loads(args.request.read_text(encoding="utf-8"))
        result = analyse(request, args.pdfs or args.request.parent / "pdfs", args.top)
    except KeyError as error:
        print(f"error: {args.request} has no {error}", file=sys.stderr)
        return 1
    except (OSError, json.JSONDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    text = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
