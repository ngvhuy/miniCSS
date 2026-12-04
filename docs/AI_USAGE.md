# AI usage

> Parts marked **TODO** must be written by the person named. Delete this note when done.

## 1. Tools and phases

| Who | Tool | Used for |
|---|---|---|
| Huy | Claude Code (in VS Code) | project setup and `run.sh`, Lark grammar (lexer + parser), AST builder, finishing and fixing semantic analysis, IR (opinion stacks), tests |
| Shoyadbek | **TODO** | **TODO** (first version of `schema.py`, `sema.py`, `test_sema.py`, `test_sema_cli.py`) |

We wrote the language design ourselves in the proposal (element types, properties, strength order,
expected output of every layer). We used AI to write code that matches it, and we checked the code
against the proposal examples.

## 2. Where AI helped

**Lexer: `#home` vs `#222222`.** Both start with `#`. One is an id selector, the other a color.
AI suggested two token rules with priorities in `grammar.lark`: `HEXCOLOR` (exactly 6 hex digits,
priority 3) and `ID_SEL` (priority 2), and to let the grammar accept `HEXCOLOR` as an id too.
So `box #abcdef` still works as an id. Test: `test_hex_looking_id` in `tests/test_ast.py`.

**IR ordering.** AI proposed giving every opinion a rank tuple `(level, specificity, order)` and
sorting by it. This turns all strength rules (inline > theme > rule > import > default,
`#id` > `.class` > type, later wins) into one `sort` call in `minicss/ir.py`.

## 3. Where AI was wrong

**`run.sh` did not run on Windows.** AI's first `run.sh` used `python3` if the command existed.
On Windows `python3` exists but is only a Microsoft Store shortcut, so every phase printed
"Python was not found" and exited with 49. We saw it the first time we ran the tests from Git Bash.
Fix: `run.sh` now checks that `python3 -c ""` really runs, and otherwise uses `python`.

**A wrong test.** AI wrote `test_positions_are_kept` expecting the `size` in
`text #a "Hi" [size: red];` at column 20. The test failed. We counted by hand: it is column 19,
so the code was right and the test was wrong. We fixed the test, not the code.

**Unchecked rules in semantic analysis.** The first version of `sema.py` did not check rules that
match no element, so `.card { padding: 16; }` from our proposal gave no error. Rules that matched
several elements also printed the same error several times. We found both by running
`tests/bad/proposal_bad.mcss` and comparing with the 7 errors in the proposal. Now unmatched rules are
checked against the element types the selector could mean, and each problem is printed once.

**TODO (Shoyadbek):** one example from your own work, or remove this line.

## 4. How we tested

- **Written by hand (in the proposal):** `tests/good/base.mcss`, `tests/good/page.mcss`,
  `tests/bad/proposal_bad.mcss` and the expected output of every layer. These are the main checks:
  the AST, the semantic errors and the IR stacks must match the proposal exactly.
- **Generated with AI, then checked by us:** one small bad file per error code
  (`tests/bad/sem001_*.mcss` … `sem007_*.mcss`, `bad_char`, `missing_semi`, `unclosed`, `empty`,
  `garbage`) and the unit tests in `tests/test_*.py`.
- Every file in `tests/bad` must exit with code 2 and no traceback at every phase (`test_ir.py`).
- Each error code in `docs/errors.md` has a test file that triggers it.
- Run all tests: `python -m unittest discover tests`. Lint: `ruff check minicss tests`.

## 5. Files we can explain line by line

| Who | File 1 | File 2 |
|---|---|---|
| Huy | **TODO** (suggestion: `minicss/ir.py`) | **TODO** (suggestion: `minicss/frontend.py`) |
| Shoyadbek | **TODO** (suggestion: `minicss/sema.py`) | **TODO** (suggestion: `minicss/schema.py`) |
