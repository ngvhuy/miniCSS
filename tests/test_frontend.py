import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(phase, path):
    p = subprocess.run([sys.executable, "-m", "minicss", "--phase", phase, str(path)],
                       cwd=ROOT, capture_output=True, text=True, check=False)
    return p.returncode, p.stdout, p.stderr


class FrontendTest(unittest.TestCase):
    def test_good_programs_parse(self):
        for f in sorted((ROOT / "tests/good").glob("*.mcss")):
            for phase in ("lex", "parse"):
                with self.subTest(file=f.name, phase=phase):
                    code, _, err = run(phase, f)
                    self.assertEqual(code, 0, err)

    def test_bad_programs_exit_2(self):
        expected = {
            "bad_char.mcss": "LEX001",
            "garbage.mcss": "LEX002",
            "missing_semi.mcss": "PAR001",
            "unclosed.mcss": "PAR002",
            "empty.mcss": "LEX003",
        }
        for name, code_str in expected.items():
            with self.subTest(file=name):
                code, out, err = run("parse", ROOT / "tests/bad" / name)
                self.assertEqual(code, 2)
                self.assertEqual(out, "")
                self.assertIn(f"error[{code_str}]", err)

    def test_token_has_line_and_column(self):
        _, out, _ = run("lex", ROOT / "tests/good/simple.mcss")
        self.assertEqual(out.splitlines()[0], "1:1\tTREE\ttree")


if __name__ == "__main__":
    unittest.main()
