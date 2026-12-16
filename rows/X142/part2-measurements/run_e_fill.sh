#!/bin/bash
# 5 A B B A pairs of e_fill.py; A = baseline (main 69c0b783), B = candidate.
PY=/home/user/cleverly-tmle/.venv/bin/python
A=/tmp/wt-x142base/src; B=/tmp/wt-x142b/src
for i in 1 2 3 4 5; do
  for arm in A B B A; do
    src=$A; [ $arm = B ] && src=$B
    echo -n "pair $i $arm: "; PYTHONPATH=$src $PY e_fill.py
  done
done
