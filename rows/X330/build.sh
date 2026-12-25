#!/bin/bash
# build.sh <tree>: rebuild the split in a tree whose _support_rows.py is old.py's version
set -e
T=$1; PY=/home/user/cleverly-tmle/.venv/bin
rm -rf $T/src/cleverly/_support_families
PYTHONPATH=$2/src $PY/python /home/user/x330/split_registry.py $2/src/cleverly/_support_rows.py $T/src/cleverly
cd $T; F="src/cleverly/_support_rows.py src/cleverly/_support_families"
[ -f src/cleverly/_support_families/__init__.py ] || echo '"""The support rows and their tables, one module per estimator family."""' > src/cleverly/_support_families/__init__.py
$PY/ruff check --fix --unsafe-fixes --select F841,I,F401,RUF022 -q $F || true
$PY/ruff format -q $F
$PY/ruff check $F
