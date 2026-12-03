from pathlib import Path

from lark import Lark
from lark.exceptions import UnexpectedCharacters, UnexpectedEOF, UnexpectedToken

from .errors import CompileError

_GRAMMAR = (Path(__file__).parent / "grammar.lark").read_text(encoding="utf-8")
_parser = Lark(_GRAMMAR, parser="lalr", lexer="basic", propagate_positions=True)

# Lark gives punctuation names like LSQB; print the names we use in the docs.
_TOKEN_NAMES = {
    "SEMICOLON": "SEMI",
    "LSQB": "LBRACKET",
    "RSQB": "RBRACKET",
}


def token_name(tok):
    return _TOKEN_NAMES.get(tok.type, tok.type)


def tokenize(text):
    try:
        tokens = list(_parser.lex(text))
    except UnexpectedCharacters as e:
        raise CompileError("LEX001", f"unexpected character {text[e.pos_in_stream]!r}",
                           e.line, e.column) from None
    if not tokens:
        raise CompileError("LEX003", "file is empty (no tokens)")
    return tokens


def parse(text):
    tokenize(text)  # report lexical errors with the LEX code first
    try:
        return _parser.parse(text)
    except UnexpectedEOF:
        lines = text.split("\n")
        raise CompileError("PAR002", "unexpected end of file",
                           len(lines), len(lines[-1]) + 1) from None
    except UnexpectedToken as e:
        if e.token.type == "$END":
            lines = text.split("\n")
            raise CompileError("PAR002", "unexpected end of file",
                               len(lines), len(lines[-1]) + 1) from None
        raise CompileError("PAR001", f"unexpected {token_name(e.token)} {str(e.token)!r}",
                           e.line, e.column) from None
