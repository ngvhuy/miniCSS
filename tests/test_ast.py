import unittest
from pathlib import Path

from minicss.ast import (
    Bool,
    Color,
    Decl,
    Document,
    Element,
    Import,
    Int,
    Length,
    Rule,
    Selector,
    String,
    Theme,
    UseTheme,
    build_ast,
)
from minicss.frontend import parse

ROOT = Path(__file__).resolve().parent.parent


def ast_of(text):
    return build_ast(parse(text))


class AstTest(unittest.TestCase):
    def test_page_matches_proposal(self):
        doc = ast_of((ROOT / "tests/good/page.mcss").read_text(encoding="utf-8"))
        expected = Document(
            imports=[Import("base.mcss")],
            uses=[UseTheme("dark")],
            tree=[Element("page", id="home", children=[
                Element("box", id="header", classes=["card"], children=[
                    Element("text", id="title", content="Welcome"),
                    Element("text", id="subtitle", classes=["muted"],
                            content="Compilers are fun"),
                ]),
                Element("button", id="buy", classes=["primary"], content="Buy now",
                        inline=[Decl("color", Color("yellow"))]),
            ])],
            rules=[
                Rule(Selector("class", "card"), [Decl("padding", Length(16))]),
                Rule(Selector("class", "muted"), [Decl("color", Color("gray"))]),
                Rule(Selector("id", "title"), [Decl("size", Int(24))]),
                Rule(Selector("class", "primary"),
                     [Decl("background", Color("blue")), Decl("color", Color("white"))]),
            ],
            themes=[
                Theme("dark", [
                    Rule(Selector("type", "page"), [Decl("background", Color("#222222"))]),
                    Rule(Selector("type", "text"), [Decl("color", Color("white"))]),
                ]),
                Theme("light", [
                    Rule(Selector("type", "page"), [Decl("background", Color("white"))]),
                ]),
            ],
        )
        self.assertEqual(doc, expected)

    def test_value_types(self):
        doc = ast_of('tree { image #i [visible: false; width: 50px; src: "a.png"]; }\n'
                     'style { text { bold: true; size: 3; } }')
        self.assertEqual(doc.tree[0].inline, [
            Decl("visible", Bool(False)),
            Decl("width", Length(50)),
            Decl("src", String("a.png")),
        ])
        self.assertEqual(doc.rules[0].decls, [Decl("bold", Bool(True)), Decl("size", Int(3))])

    def test_positions_are_kept(self):
        doc = ast_of('tree {\n  page #home {\n    text #a "Hi" [size: red];\n  }\n}')
        text = doc.tree[0].children[0]
        self.assertEqual((text.line, text.column), (3, 5))
        decl = text.inline[0]
        self.assertEqual((decl.line, decl.column), (3, 19))
        self.assertEqual((decl.value.line, decl.value.column), (3, 25))

    def test_hex_looking_id(self):
        doc = ast_of("tree { box #abcdef; }")
        self.assertEqual(doc.tree[0].id, "abcdef")

    def test_several_blocks_are_merged(self):
        doc = ast_of("tree { page #a; } style { #a { padding: 1px; } }\n"
                     "tree { page #b; } style { #b { padding: 2px; } }")
        self.assertEqual([e.id for e in doc.tree], ["a", "b"])
        self.assertEqual([r.selector.name for r in doc.rules], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
