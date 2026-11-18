#!/bin/bash
# The third lane that ran the J3b and J3d 10k acceptance cells (run by hand in the thread, 17:10 to 17:14).
cd /tmp/claude-0/j3/h; P=/home/user/cleverly-tmle/.venv/bin/python; O=/tmp/claude-0/j3/runs/accept.jsonl
( $P drive.py J3b weights 10000 7 accept --extra /tmp/claude-0/j3/pk/w10k-T2.pkl --seed 84 --cpu 3 --repeats 5 --out $O
  $P drive.py J3d learned 10000 24 accept --extra 10 --seed 86 --cpu 3 --repeats 5 --out $O ) > /tmp/claude-0/j3/runs/accept-lane3.log 2>&1
