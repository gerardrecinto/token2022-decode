import json
import sys

from . import decode, parse_input


def main(argv=None) -> int:
    args = sys.argv[1:] if argv is None else argv
    text = " ".join(args) if args else sys.stdin.read()
    try:
        print(json.dumps(decode(parse_input(text)), indent=2))
    except ValueError as err:
        print(f"error: {err}", file=sys.stderr)
        print("usage: python -m token2022_decode <hex or base64 instruction data>", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
