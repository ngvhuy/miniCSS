# Work plan (temporary)

> Working notes for the two of us. **Delete this file before the final push.**
> Final push deadline: **Sat Dec 6**. Demo rules: see the Demo Checklist PDF from the course.

Members: **Huy** (`ngvhuy`) and **Shoyadbek** (`Shoyadbek2006`).
Owners below are a first split. Change them if you want, but keep one owner per task.
Both of us must be able to explain every file, so review each other's work.

## Status

| Phase | Command | State |
|---|---|---|
| Lexer | `./run.sh --phase lex f.mcss` | done |
| Parser | `./run.sh --phase parse f.mcss` | done |
| AST | (used by sema) | done |
| Semantic analysis | `./run.sh --phase sema f.mcss` | done |
| IR (opinion stacks) | `./run.sh --phase ir f.mcss` | done |
| Flattened output (bonus) | optional | todo |

## Rules for every phase

- Good program: print only the result, exit **0**.
- Bad program: print one line per error to stderr, exit **2**.
  Format: `file:line:col: error[CODE]: message`
- Compiler bug: exit **1**. This must never happen on a demo file.
- No debug prints, no "Starting lexer...", no timing output.
- Every new error code goes into `docs/errors.md` **and** gets a test file in `tests/bad/` that triggers it.
  A code that no test can trigger costs points.
- No dead code. Delete unused functions before pushing.
- Each phase needs 3 demo files: one easy, one medium, one with errors.

## Step 1: AST (Huy, by Dec 1)

- [x] `minicss/ast.py`: dataclasses `Document`, `Element`, `Rule`, `Theme`, `Selector`, `Value`.
      Every node keeps `line` and `column` (needed for error messages).
- [x] Lark `Transformer` that turns the parse tree into the AST.
- [x] Values get typed here: `Color` (name or `#RRGGBB`), `Length` (`16px`), `Int`, `Bool` (`true/false`), `String`.
- [x] Unit test: `tests/good/page.mcss` gives the AST shown in the proposal (Layer 3).

## Step 2: Semantic analysis (Shoyadbek, by Dec 3)

- [x] `minicss/sema.py`: build the element table with paths from nesting (`/home/header/title`).
- [x] Load imports relative to the importing file. Detect import cycles.
- [x] Checks and codes (from the proposal's `bad.mcss`):

| Code | Check |
|---|---|
| SEM001 | imported file not found |
| SEM002 | `use theme` names a theme that is not defined |
| SEM003 | unknown element type (`txt`) |
| SEM004 | property is not allowed on this element type |
| SEM005 | wrong value type (`size: red`, `padding: 16`) |
| SEM006 | id used twice |
| SEM007 | import cycle |

Warning SEM008: rule matches no element (exit code stays 0).

- [x] Rule that matches no element: warning only (stderr, exit stays 0). Decide if we keep it.
- [x] `--phase sema` on a good file prints the element table + `Semantic analysis: OK`.
- [x] One bad test file per code in `tests/bad/`, rows added to `docs/errors.md`.

Element types and allowed properties are in the proposal (table "Element types and their properties").
Put that table in one place in code (e.g. `minicss/schema.py`) so adding a property is one edit.

## Step 3: IR = opinion stacks (Huy, by Dec 4)

- [x] `minicss/ir.py`: for every (element path, property), list all opinions strong to weak:
      inline > theme > rules in this file (`#id` > `.class` > type) > import > default.
      Same level: the rule written later wins.
- [x] `--phase ir` prints the stacks like proposal Layer 5, and the winner of each stack.
- [x] Be ready to say what the IR does that the tree does not: rules are gone, each element has
      its full list of opinions sorted by strength, defaults are filled in.
- [x] Test the "waterfall": `use theme "light"` gives `title.color = navy`, `subtitle.color = gray`.

## Step 4: Bonus, only if Steps 1–3 are done (Shoyadbek, Dec 5)

- [x] Flattened `.mcss` output (proposal Layer 7): `./run.sh --phase flatten f.mcss`
- [ ] (optional) small HTML preview

## Step 5: Docs and demo prep (both, Dec 5–6)

- [ ] `docs/AI_USAGE.md`, five short parts, about **our** project:
  1. Which AI tools, for which phase
  2. One example where AI helped
  3. One example where AI was wrong and how we fixed it
  4. How we tested (hand-written vs generated)
  5. Two files each of us can explain line by line
- [ ] Check `empty.mcss` and `garbage.mcss` on every phase: exit 2, no Python traceback.
- [ ] Practice the 10-minute order: language intro, lex, parse, 3 bad programs, IR, live test, questions.
- [ ] Each of us can answer: "Which file checks if a name is declared?" and
      "To add a new keyword, which files change and in what order?"
      (answer: `grammar.lark` → `ast.py` → `sema.py`/`schema.py` → `ir.py` → tests + `docs/errors.md`).
- [ ] Delete this `PLAN.md`, run all tests, final push **by Dec 6**.

## How we work in git

> **Reminder (Dec 4).** Twice now (`sema`, then `flatten`, both on Dec 3) files were uploaded on the
> GitHub website straight to `main`, and some changed files were missing (`__main__.py`, test files).
> Each time `main` was broken: 10/16 and then 5/32 tests failed, until it was fixed in a pull request.
> `flatten.py` also expected `build_ir()` to return a dict, but the `build_ir()` on `main` returns a
> list of `ElementIR`. Pull first, then build on what is really in `main`.
>
> Please, from now on:
> 1. `git pull` before you start, so you work on the latest code.
> 2. Use git, not "Add files via upload". `git status` shows **every** file you changed.
> 3. Push to a branch and open a pull request. Do not push to `main` directly.
> 4. Run `python -m unittest discover tests` and make sure all tests pass before you push.
>
> ```bash
> git pull
> git checkout -b my-change
> # ... edit ...
> python -m unittest discover tests
> git status            # check nothing is missing
> git add -A
> git commit -m "Say what changed"
> git push -u origin my-change
> # then open the pull request on GitHub
> ```

- Pull before you start: `git pull --rebase`.
- One branch per step (`ast`, `sema`, `ir`), open a pull request, the other one reviews and merges.
- Short commit messages that say what changed, e.g. `Add SEM005 type check for property values`.
- Run `python -m unittest discover tests` before every push.
