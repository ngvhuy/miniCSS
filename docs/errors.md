# Error codes

Every error is printed as `file:line:col: error[CODE]: message` and the compiler exits with code 2.

| Code   | Phase  | Meaning                                   | Example test               |
|--------|--------|-------------------------------------------|----------------------------|
| LEX001 | lexer  | character that cannot start any token     | tests/bad/bad_char.mcss    |
| LEX002 | lexer  | file is not valid UTF-8                   | tests/bad/garbage.mcss     |
| PAR001 | parser | token in a place the grammar does not allow | tests/bad/missing_semi.mcss |
| PAR002 | parser | file ends too early (or is empty)         | tests/bad/unclosed.mcss    |
