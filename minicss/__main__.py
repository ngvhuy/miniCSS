import argparse
import sys

from .errors import CompileError
from .frontend import parse, token_name, tokenize

OK, INTERNAL_ERROR, USER_ERROR = 0, 1, 2


def run_lex(text):
    for tok in tokenize(text):
        print(f"{tok.line}:{tok.column}\t{token_name(tok)}\t{tok}")


def run_parse(text):
    print(parse(text).pretty(), end="")


PHASES = {"lex": run_lex, "parse": run_parse}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="run.sh")
    ap.add_argument("--phase", required=True, choices=PHASES)
    ap.add_argument("file")
    args = ap.parse_args(argv)

    try:
        with open(args.file, "rb") as f:
            raw = f.read()
    except OSError as e:
        print(f"{args.file}: error[IO001]: cannot read file: {e.strerror}", file=sys.stderr)
        return USER_ERROR

    try:
        text = raw.decode("utf-8")
        PHASES[args.phase](text)
    except UnicodeDecodeError as e:
        print(f"{args.file}:1:1: error[LEX002]: file is not valid UTF-8 (byte {e.start})",
              file=sys.stderr)
        return USER_ERROR
    except CompileError as e:
        print(e.format(args.file), file=sys.stderr)
        return USER_ERROR
    except Exception as e:  # noqa: BLE001  (a bug in the compiler, not in the input)
        print(f"internal compiler error: {type(e).__name__}: {e}", file=sys.stderr)
        return INTERNAL_ERROR
    return OK


if __name__ == "__main__":
    sys.exit(main())
