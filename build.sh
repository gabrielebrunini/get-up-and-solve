#!/usr/bin/env bash
# Rebuilds the whole book. PUZZLES=1 also regenerates the puzzles, which changes nothing unless the generator was edited.
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-python3}"
[ "${PUZZLES:-0}" = 1 ] && "$PY" src/puzzles.py
"$PY" src/book.py
"$PY" src/cover.py
"$PY" src/assets.py
"$PY" src/qa.py
