# miniCSS

A small style-cascade compiler for EC3204 (Programming Languages and Compilers, 2026 Fall).

miniCSS describes a page as a tree of elements plus style rules. A property can get a value
from several places (inline, theme, rule, import, default). The compiler collects these
opinions, picks the winner by strength, and writes one flattened page.

Strength (strong to weak): inline > theme > rules in this file (`#id` > `.class` > type) > import > default.

## Run

```bash
pip install -r requirements.txt
./run.sh --phase lex   tests/good/page.mcss
./run.sh --phase parse tests/good/page.mcss
./run.sh --phase sema  tests/good/page.mcss
./run.sh --phase ir    tests/good/page.mcss
./run.sh --phase flatten tests/good/page.mcss   # bonus: flattened page
```

Exit codes: `0` program is fine, `2` error in the program, `1` bug in the compiler.

## Layout

```
minicss/grammar.lark   Lark grammar (LALR)
minicss/frontend.py    lexer + parser, turns Lark errors into error codes
minicss/ast.py         AST classes and the parse tree -> AST builder
minicss/schema.py      element types, their properties, types and defaults
minicss/sema.py        semantic checks, element paths, imports
minicss/ir.py          opinion stacks: every opinion for every (element, property)
minicss/flatten.py     flattened page: the winning value of every property, inline
minicss/__main__.py    command line, exit codes
docs/errors.md         every error code the compiler can report
tests/good, tests/bad  example programs
```

## Tests

```bash
python -m unittest discover tests
```

## Status

- [x] Lexer
- [x] Parser
- [x] AST + semantic analysis
- [x] Composition IR (opinion stacks); the first opinion in each stack wins
- [x] Flattened output (bonus): `--phase flatten`
