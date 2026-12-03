import argparse
import sys

from .ast import build_ast
from .errors import CompileError
from .frontend import parse, token_name, tokenize
from .sema import analyze

OK, INTERNAL_ERROR, USER_ERROR = 0, 1, 2


def run_lex(text, filename):
    for tok in tokenize(text):
        print(f"{tok.line}:{tok.column}\t{token_name(tok)}\t{tok}")
    return OK


def run_parse(text, filename):
    print(parse(text).pretty(), end="")
    return OK


def check(text, filename):
    """Parse and analyze. Prints warnings; returns None if there were errors."""
    result = analyze(build_ast(parse(text)), filename)
    for issue in result.issues:
        print(issue.format(), file=sys.stderr)
    return None if result.errors else result


def run_sema(text, filename):
    result = check(text, filename)
    if result is None:
        return USER_ERROR
    print("path\ttype\tclasses")
    for info in result.elements:
        classes = " ".join(info.element.classes) or "-"
        print(f"{info.path}\t{info.element.type}\t{classes}")
    imports = ", ".join(f"{f} ({sum(1 for _, s in result.imported_rules if s == f)} rules)"
                        for f in result.imported_files) or "-"
    themes = ", ".join(t.name for t in result.themes) or "-"
    print(f"\nImports: {imports}\nThemes: {themes}\nSelected: {result.selected_theme or '-'}")
    print("Semantic analysis: OK")
    return OK


PHASES = {"lex": run_lex, "parse": run_parse, "sema": run_sema}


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
        return PHASES[args.phase](text, args.file)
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


if __name__ == "__main__":
    sys.exit(main())
