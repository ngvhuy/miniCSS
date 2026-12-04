#!/usr/bin/env bash
# Usage: ./run.sh --phase lex|parse|sema|ir|flatten <file>
DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PY="${PYTHON:-python3}"
"$PY" -c "" >/dev/null 2>&1 || PY=python
PYTHONPATH="$DIR${PYTHONPATH:+:$PYTHONPATH}" exec "$PY" -m minicss "$@"
