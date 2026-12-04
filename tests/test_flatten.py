import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from minicss.ast import build_ast
from minicss.flatten import render_flattened
from minicss.frontend import parse
from minicss.ir import build_ir
from minicss.sema import analyze

ROOT = Path(__file__).resolve().parents[1]


class FlattenTests(unittest.TestCase):
    def load(self, filename):
        text = (ROOT / "tests" / "good" / filename).read_text(encoding="utf-8")
        document = build_ast(parse(text))
        result = analyze(document, ROOT / "tests" / "good" / filename)
        self.assertEqual(result.errors, [])
        return document, result

    def test_dark_theme_matches_proposal_flattened_values(self):
        document, result = self.load("page.mcss")
        output = render_flattened(document, result)
        self.assertIn('page #home [background: #222222; padding: 0px]', output)
        self.assertIn('text #title "Welcome" [color: white; size: 24; bold: false; visible: true];', output)
        self.assertIn('text #subtitle "Compilers are fun" [color: white; size: 14; bold: false; visible: true];', output)
        self.assertIn('button #buy "Buy now" [color: yellow; background: blue; size: 14; visible: true];', output)
        self.assertNotIn("import ", output)
        self.assertNotIn("theme ", output)
        self.assertNotIn("style {", output)

    def test_light_theme_waterfall(self):
        source = (ROOT / "tests/good/page.mcss").read_text(encoding="utf-8")
        source = source.replace('use theme "dark";', 'use theme "light";')
        document = build_ast(parse(source))
        with tempfile.TemporaryDirectory() as temp:
            main_file = Path(temp) / "page.mcss"
            base_file = Path(temp) / "base.mcss"
            main_file.write_text(source, encoding="utf-8")
            base_file.write_text((ROOT / "tests/good/base.mcss").read_text(encoding="utf-8"), encoding="utf-8")
            result = analyze(document, main_file)
        output = render_flattened(document, result)
        self.assertIn('text #title "Welcome" [color: navy; size: 24;', output)
        self.assertIn('text #subtitle "Compilers are fun" [color: gray; size: 14;', output)
        self.assertIn('page #home [background: white;', output)

    def test_ir_keeps_strongest_opinion_first(self):
        document, result = self.load("page.mcss")
        stacks = {el.path: el.stacks for el in build_ir(document, result)}
        title_color = stacks["/home/header/title"]["color"]
        self.assertEqual(title_color[0].source, "theme(dark) text")
        self.assertEqual(title_color[0].value.value, "white")
        buy_color = stacks["/home/buy"]["color"]
        self.assertEqual(buy_color[0].source, "inline")
        self.assertEqual(buy_color[0].value.value, "yellow")

    def test_cli_flatten_output_can_be_parsed_and_semantically_checked(self):
        source = ROOT / "tests/good/page.mcss"
        completed = subprocess.run(
            [sys.executable, "-m", "minicss", "--phase", "flatten", str(source)],
            cwd=ROOT, text=True, capture_output=True, check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        flat_doc = build_ast(parse(completed.stdout))
        with tempfile.TemporaryDirectory() as temp:
            flat_file = Path(temp) / "page.flat.mcss"
            flat_file.write_text(completed.stdout, encoding="utf-8")
            flat_result = analyze(flat_doc, flat_file)
        self.assertEqual(flat_result.errors, [])
        self.assertEqual(flat_doc.imports, [])
        self.assertEqual(flat_doc.rules, [])
        self.assertEqual(flat_doc.themes, [])
        self.assertEqual(flat_doc.uses, [])

    def test_cli_rejects_semantically_invalid_input(self):
        source = ROOT / "tests/bad/sem005_wrong_type.mcss"
        completed = subprocess.run(
            [sys.executable, "-m", "minicss", "--phase", "flatten", str(source)],
            cwd=ROOT, text=True, capture_output=True, check=False,
        )
        self.assertEqual(completed.returncode, 2)
        self.assertEqual(completed.stdout, "")
        self.assertIn("error[SEM005]", completed.stderr)


if __name__ == "__main__":
    unittest.main()
