import tempfile
import unittest
from pathlib import Path

from minicss.ast import build_ast
from minicss.frontend import parse
from minicss.sema import analyze


class SemanticTest(unittest.TestCase):
    def test_proposal_page_element_paths_and_validity(self):
        root = Path(__file__).resolve().parent.parent
        source = root / "tests/good/page.mcss"
        result = analyze(build_ast(parse(source.read_text())), source)
        self.assertEqual(result.errors, [])
        self.assertEqual([x.path for x in result.elements], [
            "/home", "/home/header", "/home/header/title",
            "/home/header/subtitle", "/home/buy",
        ])
        self.assertEqual(result.selected_theme, "dark")

    def test_all_semantic_error_codes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "bad.mcss"
            source.write_text('import "missing.mcss";\n'
                              'use theme "blue";\n'
                              'tree { page #home { txt #a "Hi"; '
                              'text #b "One" [size: red]; '
                              'image #b [color: white]; } }\n'
                              'style { .card { padding: 16; } }\n')
            result = analyze(build_ast(parse(source.read_text())), source)
            self.assertEqual({e.code for e in result.errors},
                             {"SEM001", "SEM002", "SEM003", "SEM004", "SEM005", "SEM006"})
            self.assertEqual(len(result.warnings), 1)

    def test_import_cycle(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            a, b = root / "a.mcss", root / "b.mcss"
            a.write_text('import "b.mcss"; tree { page #p; }')
            b.write_text('import "a.mcss"; style { page { padding: 2px; } }')
            result = analyze(build_ast(parse(a.read_text())), a)
            self.assertIn("SEM007", {e.code for e in result.errors})


    def test_proposal_bad_example(self):
        source = "tests/bad/proposal_bad.mcss"
        text = (Path(__file__).resolve().parent.parent / source).read_text()
        result = analyze(build_ast(parse(text)), source)
        self.assertEqual([(e.line, e.code) for e in result.errors], [
            (1, "SEM001"), (2, "SEM002"), (6, "SEM003"), (7, "SEM005"),
            (8, "SEM006"), (8, "SEM004"), (13, "SEM005"),
        ])
        self.assertEqual([(w.line, w.code) for w in result.warnings], [(13, "SEM008")])
        self.assertTrue(all(e.filename == source for e in result.errors))

    def test_same_problem_reported_once(self):
        text = ("tree { page #p { text #a; text #b .x; text #c .x; } }\n"
                "style { .x { size: red; } }")
        result = analyze(build_ast(parse(text)), "x.mcss")
        self.assertEqual([e.code for e in result.errors], ["SEM005"])

    def test_unmatched_rule_with_unknown_property(self):
        result = analyze(build_ast(parse("tree { page #p; } style { #nope { colour: red; } }")),
                         "x.mcss")
        self.assertEqual([e.code for e in result.errors], ["SEM004"])

if __name__ == "__main__":
    unittest.main()
