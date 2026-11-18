#!/bin/bash
cd /tmp/claude-0/j3/h; P=/home/user/cleverly-tmle/.venv/bin/python; O=/tmp/claude-0/j3/runs/pilot.jsonl
lane1() {
  $P drive.py J3a sdr 10000 5 pilot --extra 6 --seed 72 --cpu 1 --out $O
  $P drive.py J3a sdr 100000 5 pilot --extra 6 --seed 70 --cpu 1 --out $O
  $P drive.py J3a sdr 300000 5 pilot --extra 6 --seed 71 --cpu 1 --out $O
}
lane2() {
  $P drive.py J3b weights 10000 5 pilot --extra /tmp/claude-0/j3/pk/w10k-T2.pkl --seed 74 --cpu 2 --out $O
  $P drive.py J3b weights 300000 5 pilot --extra /tmp/claude-0/j3/pk/w300k-T6.pkl --seed 73 --cpu 2 --out $O
  $P drive.py J3d learned 10000 5 pilot --extra 10 --seed 76 --cpu 2 --out $O
  $P drive.py J3d learned 100000 5 pilot --extra 10 --seed 77 --cpu 2 --out $O
  $P drive.py J3d learned 1000000 5 pilot --extra 10 --seed 75 --cpu 2 --out $O
}
lane1 > /tmp/claude-0/j3/runs/pilot-lane1.log 2>&1 &
lane2 > /tmp/claude-0/j3/runs/pilot-lane2.log 2>&1 &
wait; echo done
