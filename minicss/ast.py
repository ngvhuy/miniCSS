"""AST for miniCSS and the Transformer that builds it from the Lark parse tree.

Every node keeps line/column for error messages. They are left out of ==
so tests can compare trees without writing positions.
"""
from dataclasses import dataclass, field

from lark import Token, Transformer, v_args


def _pos():
    return field(default=0, compare=False, repr=False)


# ---- values -------------------------------------------------------------

@dataclass
class Color:
    value: str          # a name like "red" or a hex code like "#222222"
    line: int = _pos()
    column: int = _pos()


@dataclass
class Length:
    px: int
    line: int = _pos()
    column: int = _pos()


@dataclass
class Int:
    value: int
    line: int = _pos()
    column: int = _pos()


@dataclass
class Bool:
    value: bool
    line: int = _pos()
    column: int = _pos()


@dataclass
class String:
    value: str          # without the quotes
    line: int = _pos()
    column: int = _pos()


# ---- structure ----------------------------------------------------------

@dataclass
class Decl:
    name: str
    value: Color | Length | Int | Bool | String
    line: int = _pos()
    column: int = _pos()


@dataclass
class Selector:
    kind: str           # "type", "id" or "class"
    name: str           # without "#" or "."
    line: int = _pos()
    column: int = _pos()


@dataclass
class Element:
    type: str
    id: str | None = None
    classes: list[str] = field(default_factory=list)
    content: str | None = None
    inline: list[Decl] = field(default_factory=list)
    children: list["Element"] = field(default_factory=list)
    line: int = _pos()
    column: int = _pos()


@dataclass
class Rule:
    selector: Selector
    decls: list[Decl]
    line: int = _pos()
    column: int = _pos()


@dataclass
class Theme:
    name: str
    rules: list[Rule]
    line: int = _pos()
    column: int = _pos()


@dataclass
class Import:
    path: str
    line: int = _pos()
    column: int = _pos()


@dataclass
class UseTheme:
    name: str
    line: int = _pos()
    column: int = _pos()


@dataclass
class Document:
    imports: list[Import] = field(default_factory=list)
    uses: list[UseTheme] = field(default_factory=list)   # sema checks there is at most one
    tree: list[Element] = field(default_factory=list)
    rules: list[Rule] = field(default_factory=list)
    themes: list[Theme] = field(default_factory=list)


# ---- parse tree -> AST --------------------------------------------------

def _at(tok):
    return {"line": tok.line, "column": tok.column}


def _unquote(tok):
    return tok[1:-1]


@v_args(meta=True)
class AstBuilder(Transformer):
    def start(self, meta, items):
        doc = Document()
        for item in items:
            if isinstance(item, Import):
                doc.imports.append(item)
            elif isinstance(item, UseTheme):
                doc.uses.append(item)
            elif isinstance(item, Theme):
                doc.themes.append(item)
            elif item[0] == "tree":
                doc.tree.extend(item[1])
            else:  # ("style", rules)
                doc.rules.extend(item[1])
        return doc

    def import_stmt(self, meta, items):
        return Import(_unquote(items[0]), meta.line, meta.column)

    def use_theme(self, meta, items):
        return UseTheme(_unquote(items[0]), meta.line, meta.column)

    def tree_block(self, meta, items):
        return ("tree", items)

    def style_block(self, meta, items):
        return ("style", items)

    def theme_def(self, meta, items):
        name, *rules = items
        return Theme(str(name), rules, meta.line, meta.column)

    def element(self, meta, items):
        el = Element(str(items[0]), line=meta.line, column=meta.column)
        for item in items[1:]:
            if isinstance(item, Selector) and item.kind == "id":
                el.id = item.name
            elif isinstance(item, Selector):
                el.classes.append(item.name)
            elif isinstance(item, Token):          # the STRING content
                el.content = _unquote(item)
            elif item[0] == "inline":
                el.inline = item[1]
            else:                                  # ("body", children)
                el.children = item[1]
        return el

    def leaf(self, meta, items):
        return ("body", [])

    def children(self, meta, items):
        return ("body", items)

    def inline(self, meta, items):
        return ("inline", items)

    def rule(self, meta, items):
        selector, *decls = items
        return Rule(selector, decls, meta.line, meta.column)

    def type_sel(self, meta, items):
        return Selector("type", str(items[0]), **_at(items[0]))

    def id_sel(self, meta, items):
        return Selector("id", items[0][1:], **_at(items[0]))

    def class_sel(self, meta, items):
        return Selector("class", items[0][1:], **_at(items[0]))

    def decl(self, meta, items):
        name, value = items
        return Decl(str(name), _value(value), **_at(name))


def _value(tok):
    pos = _at(tok)
    if tok.type == "LENGTH":
        return Length(int(tok[:-2]), **pos)
    if tok.type == "INT":
        return Int(int(tok), **pos)
    if tok.type == "STRING":
        return String(_unquote(tok), **pos)
    if tok in ("true", "false"):
        return Bool(tok == "true", **pos)
    return Color(str(tok), **pos)   # NAME or HEXCOLOR; sema checks the color name


def build_ast(tree):
    return AstBuilder().transform(tree)
