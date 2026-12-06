# AI usage

The language design and the expected output of every layer come from our proposal, which we wrote
ourselves. We used AI to write code that matches it, and checked the code against the proposal examples.
Who wrote which file is listed in the README ("Team").

## 1. Tools and phases

| Who | Tool | Used for |
|---|---|---|
| Huy | Claude Code (in VS Code) | setup and `run.sh`, Lark grammar (lexer + parser), AST builder, sema phase in the command line and fixes in `sema.py`, IR (opinion stacks), fixing `flatten.py`, tests |
| Shoyadbek | ChatGPT | First implementation of schema.py (element/property types and defaults), sema.py (semantic analysis), and flatten.py (flattened output), together with their initial tests. I reviewed the generated code and checked it against the proposal examples. |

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

Centralized element schema. ChatGPT helped implement schema.py as a single source of truth for the supported element types, their allowed properties, expected value types, and default values. This avoided repeating property definitions throughout semantic analysis and flattening. For example, a text element allows color, size, bold, and visible, while an image element allows width, height, src, and visible.

Semantic analysis. ChatGPT helped create the first version of sema.py. It suggested representing elements with their hierarchical paths, recursively walking the element tree, loading imported files, detecting import cycles, checking theme references, and validating declarations against the centralized schema. It also helped implement the semantic error codes SEM001–SEM007 and the unmatched-selector warning SEM008.

Flattened output. ChatGPT helped implement the first version of flatten.py. It uses the resolved opinions from the IR to write a new miniCSS document containing inline property values. The output keeps the element hierarchy but removes imports, themes, and style rules.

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

The first AI-generated version of sema.py did not fully handle rules that matched no elements. For example, a selector such as .card could be declared even when no element had that class, without producing a diagnostic. We identified this while checking the semantic behavior against the proposal examples. The implementation was then extended to report unmatched selectors as SEM008 warnings.
The initial validation approach could report the same invalid declaration multiple times when a rule matched several elements. This made the output unnecessarily repetitive. We identified the issue during testing and refined the validation behavior so that diagnostics would be clearer.

## 4. How we tested

- **Written by hand (in our proposal):** `tests/good/base.mcss`, `tests/good/page.mcss`,
  `tests/bad/proposal_bad.mcss` and the expected output of every layer. These are the main checks:
  the AST, the semantic errors, the IR stacks and the flattened page must match the proposal exactly.
- **Generated with AI, then checked by us:**
  - Huy: one small bad file per error code (`tests/bad/*.mcss`), `test_frontend.py`, `test_ast.py`,
    `test_ir.py`
  - Shoyadbek: test_sema.py, test_sema_cli.py, and test_flatten.py were initially generated with
    ChatGPT based on the proposal requirements and examples. We reviewed and ran them, checking
    semantic error codes, element paths, import-cycle detection, theme resolution, and the flattened
    output against the expected dark- and light-theme results.
- Every file in `tests/bad` must exit with code 2 and no traceback at every phase (`test_ir.py`).
- Each error code in `docs/errors.md` has a test file that triggers it.
- Run all tests: `python -m unittest discover tests`. Lint: `ruff check minicss tests`.

## 5. Files we can explain line by line

| Who | File 1 | File 2 |
|---|---|---|
| Huy | `minicss/frontend.py` (lexer + parser, Lark errors to LEX/PAR codes) | `minicss/__main__.py` (`--phase` command line, exit codes 0/1/2) |
| Shoyadbek | minicss/sema.py (semantic analysis, imports, element paths, selectors, and validation) | minicss/flatten.py (resolving opinions into a flattened miniCSS document) |
