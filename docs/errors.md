# Error codes

Every error is printed as `file:line:col: error[CODE]: message` and the compiler exits with code 2.
Warnings are printed as `file:line:col: warning[CODE]: message` and do not change the exit code.

| Code   | Phase  | Meaning                                         | Example test                          |
|--------|--------|-------------------------------------------------|---------------------------------------|
| IO001  | input  | file does not exist or cannot be read           | `./run.sh --phase lex nofile.mcss`    |
| LEX001 | lexer  | character that cannot start any token           | tests/bad/bad_char.mcss               |
| LEX002 | lexer  | file is not valid UTF-8                         | tests/bad/garbage.mcss                |
| LEX003 | lexer  | file is empty (only spaces or comments)         | tests/bad/empty.mcss                  |
| PAR001 | parser | token in a place the grammar does not allow     | tests/bad/missing_semi.mcss           |
| PAR002 | parser | file ends too early                             | tests/bad/unclosed.mcss               |
| SEM001 | sema   | imported file not found                         | tests/bad/sem001_missing_import.mcss  |
| SEM002 | sema   | `use theme` names a theme that is not defined   | tests/bad/sem002_unknown_theme.mcss   |
| SEM003 | sema   | unknown element type                            | tests/bad/sem003_unknown_element.mcss |
| SEM004 | sema   | property not allowed on this element type, or unknown property | tests/bad/sem004_disallowed_property.mcss |
| SEM005 | sema   | value has the wrong type for the property       | tests/bad/sem005_wrong_type.mcss      |
| SEM006 | sema   | id used twice                                   | tests/bad/sem006_duplicate_id.mcss    |
| SEM007 | sema   | import cycle                                    | tests/bad/sem007_cycle.mcss           |

| Warning | Phase | Meaning                     | Example test         |
|---------|-------|-----------------------------|----------------------|
| SEM008  | sema  | rule matches no element     | tests/good/base.mcss |

`tests/bad/proposal_bad.mcss` is the error example from our proposal: it reports 7 errors and 1 warning.
