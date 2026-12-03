import subprocess
import sys
import unittest
from pathlib import Path

from minicss.ast import build_ast
from minicss.frontend import parse
from minicss.ir import build_ir
from minicss.sema import analyze

ROOT = Path(__file__).resolve().parent.parent


def ir_of_file(name):
    path = f"tests/good/{name}"
    document = build_ast(parse((ROOT / path).read_text(encoding="utf-8")))
    return {el.path: el for el in build_ir(document, analyze(document, ROOT / path))}


def ir_of_text(text):
    document = build_ast(parse(text))
    return {el.path: el for el in build_ir(document, analyze(document, "x.mcss"))}


def stack(el, prop):
    return [str(o) for o in el.stacks[prop]]


class IrTest(unittest.TestCase):
    def test_proposal_stacks(self):
        ir = ir_of_file("page.mcss")
        title, subtitle, buy = ir["/home/header/title"], ir["/home/header/subtitle"], ir["/home/buy"]
        self.assertEqual(stack(title, "color"), [
            "theme(dark) text=white", "import #title=navy", "import text=black", "default=black"])
        self.assertEqual(stack(title, "size"), [
            "rule #title=24", "import #title=20", "import text=14", "default=14"])
        self.assertEqual(stack(subtitle, "color"), [
            "theme(dark) text=white", "rule .muted=gray", "import text=black", "default=black"])
        self.assertEqual(stack(buy, "color"), [
            "inline=yellow", "rule .primary=white", "import button=black", "default=black"])
        self.assertEqual(stack(buy, "background"), [
            "rule .primary=blue", "import button=gray", "default=none"])

    def test_proposal_resolution(self):
        ir = ir_of_file("page.mcss")
        self.assertEqual(ir["/home/header/title"].resolved()["color"].value, "white")
        self.assertEqual(ir["/home/header/title"].resolved()["size"].value, 24)
        self.assertEqual(ir["/home/buy"].resolved()["background"].value, "blue")

    def test_waterfall_with_light_theme(self):
        ir = ir_of_file("page_light.mcss")
        self.assertEqual(ir["/home/header/title"].resolved()["color"].value, "navy")
        self.assertEqual(ir["/home/header/subtitle"].resolved()["color"].value, "gray")
        self.assertEqual(ir["/home"].resolved()["background"].value, "white")

    def test_later_rule_wins_at_same_strength(self):
        ir = ir_of_text("tree { text #t .a .b; }\n"
                        "style { .b { size: 1; } .a { size: 2; } }")
        self.assertEqual(stack(ir["/t"], "size"), ["rule .a=2", "rule .b=1", "default=14"])

    def test_id_beats_class_even_if_written_first(self):
        ir = ir_of_text("tree { text #t .a; }\n"
                        "style { #t { size: 1; } .a { size: 2; } text { size: 3; } }")
        self.assertEqual(stack(ir["/t"], "size"),
                         ["rule #t=1", "rule .a=2", "rule text=3", "default=14"])

    def test_no_theme_selected_ignores_themes(self):
        ir = ir_of_text("tree { page #p; }\ntheme dark { page { padding: 5px; } }")
        self.assertEqual(stack(ir["/p"], "padding"), ["default=0px"])


class IrCliTest(unittest.TestCase):
    def run_ir(self, path):
        return subprocess.run([sys.executable, "-m", "minicss", "--phase", "ir", str(path)],
                              cwd=ROOT, capture_output=True, text=True, check=False)

    def test_good_files(self):
        for name in ("simple.mcss", "page.mcss", "page_light.mcss"):
            with self.subTest(file=name):
                result = self.run_ir(ROOT / "tests/good" / name)
                self.assertEqual(result.returncode, 0, result.stderr)

    def test_bad_files_exit_2(self):
        for f in sorted((ROOT / "tests/bad").glob("*.mcss")):
            with self.subTest(file=f.name):
                result = self.run_ir(f)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
