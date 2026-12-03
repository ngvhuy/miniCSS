import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(path):
    return subprocess.run(
        [sys.executable, "-m", "minicss", "--phase", "sema", str(path)],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )


class SemanticCliTest(unittest.TestCase):
    def test_each_semantic_error_has_a_demo(self):
        expected = {
            "sem001_missing_import.mcss": "SEM001",
            "sem002_unknown_theme.mcss": "SEM002",
            "sem003_unknown_element.mcss": "SEM003",
            "sem004_disallowed_property.mcss": "SEM004",
            "sem005_wrong_type.mcss": "SEM005",
            "sem006_duplicate_id.mcss": "SEM006",
            "sem007_cycle.mcss": "SEM007",
        }
        for filename, code in expected.items():
            with self.subTest(filename=filename):
                result = run(ROOT / "tests/bad" / filename)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")
                self.assertIn(f"error[{code}]", result.stderr)
                self.assertNotIn("Traceback", result.stderr)

    def test_good_page_prints_element_table(self):
        result = run(ROOT / "tests/good/page.mcss")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("/home/header/title\ttext\t-", result.stdout)
        self.assertIn("Semantic analysis: OK", result.stdout)

    def test_unmatched_rule_is_warning_only(self):
        result = run(ROOT / "tests/good/base.mcss")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("warning[SEM008]", result.stderr)
        self.assertIn("Semantic analysis: OK", result.stdout)

    def test_empty_and_invalid_utf8_exit_two_without_traceback(self):
        for filename in ("empty.mcss", "garbage.mcss"):
            with self.subTest(filename=filename):
                result = run(ROOT / "tests/bad" / filename)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn("Traceback", result.stderr)

    def test_lexer_rejects_empty_input(self):
        result = subprocess.run(
            [sys.executable, "-m", "minicss", "--phase", "lex",
             "tests/bad/empty.mcss"],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 2)
        self.assertIn("error[LEX003]", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
