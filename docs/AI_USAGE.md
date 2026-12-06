# AI usage

> Parts marked **TODO** are for Shoyadbek to fill in. Delete this note when done.

The language design and the expected output of every layer come from our proposal, which we wrote
ourselves. We used AI to write code that matches it, and checked the code against the proposal examples.
Who wrote which file is listed in the README ("Team").

## 1. Tools and phases

| Who | Tool | Used for |
|---|---|---|
| Huy | Claude Code (in VS Code) | setup and `run.sh`, Lark grammar (lexer + parser), AST builder, sema phase in the command line and fixes in `sema.py`, IR (opinion stacks), fixing `flatten.py`, tests |
| Shoyadbek | **TODO** | **TODO** (first version of `schema.py`, `sema.py`, `flatten.py` and their tests) |

## 2. Where AI helped

### Huy

**Lexer: `#home` vs `#222222`.** Both start with `#`. One is an id selector, the other a color.
AI suggested two token rules with priorities in `grammar.lark`: `HEXCOLOR` (exactly 6 hex digits,
priority 3) and `ID_SEL` (priority 2), and to let the grammar accept `HEXCOLOR` as an id too.
So `box #abcdef` still works as an id. Test: `test_hex_looking_id` in `tests/test_ast.py`.

**IR ordering.** AI proposed giving every opinion a rank tuple `(level, specificity, order)` and
sorting by it. This turns all strength rules (inline > theme > rule > import > default,
`#id` > `.class` > type, later wins) into one `sort` call in `minicss/ir.py`.

### Shoyadbek

**TODO**

## 3. Where AI was wrong

### Huy

**`run.sh` did not run on Windows.** AI's first `run.sh` used `python3` if the command existed.
On Windows `python3` exists but is only a Microsoft Store shortcut, so every phase printed
"Python was not found" and exited with 49. I saw it the first time I ran the tests from Git Bash.
Fix: `run.sh` now checks that `python3 -c ""` really runs, and otherwise uses `python`.

**A wrong test.** AI wrote `test_positions_are_kept` expecting the `size` in
`text #a "Hi" [size: red];` at column 20. The test failed. I counted by hand: it is column 19,
so the code was right and the test was wrong. I fixed the test, not the code.

### Shoyadbek

**TODO.** (Possible example, only if that code came from AI: the first `sema.py` did not check rules
that match no element, so `.card { padding: 16; }` from the proposal gave no error, and a rule that
matched several elements printed the same error several times. Found by running
`tests/bad/proposal_bad.mcss` against the 7 errors in the proposal; fixed in pull request #2.)

## 4. How we tested

- **Written by hand (in our proposal):** `tests/good/base.mcss`, `tests/good/page.mcss`,
  `tests/bad/proposal_bad.mcss` and the expected output of every layer. These are the main checks:
  the AST, the semantic errors, the IR stacks and the flattened page must match the proposal exactly.
- **Generated with AI, then checked by us:**
  - Huy: one small bad file per error code (`tests/bad/*.mcss`), `test_frontend.py`, `test_ast.py`,
    `test_ir.py`
  - Shoyadbek: `test_sema.py`, `test_sema_cli.py`, `test_flatten.py` (**TODO**: say if these were
    written by hand or with AI)
- Every file in `tests/bad` must exit with code 2 and no traceback at every phase (`test_ir.py`).
- Each error code in `docs/errors.md` has a test file that triggers it.
- Run all tests: `python -m unittest discover tests`. Lint: `ruff check minicss tests`.

## 5. Files we can explain line by line

| Who | File 1 | File 2 |
|---|---|---|
| Huy | `minicss/frontend.py` (lexer + parser, Lark errors to LEX/PAR codes) | `minicss/__main__.py` (`--phase` command line, exit codes 0/1/2) |
| Shoyadbek | **TODO** | **TODO** |
