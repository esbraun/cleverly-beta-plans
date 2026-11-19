#!/bin/bash
cd /tmp/claude-0/j3/h; P=/home/user/cleverly-tmle/.venv/bin/python; O=/tmp/claude-0/j3/runs/accept.jsonl; PO=/tmp/claude-0/j3/runs/pilot.jsonl
lane1() {
  $P drive.py J3a sdr 300000 15 accept --extra 6 --seed 81 --cpu 1 --out $O
}
lane2() {
  $P drive.py J3b weights 10000 5 pilot-r5 --extra /tmp/claude-0/j3/pk/w10k-T2.pkl --seed 74 --cpu 2 --repeats 5 --out $PO
  $P drive.py J3d learned 10000 5 pilot-r5 --extra 10 --seed 76 --cpu 2 --repeats 5 --out $PO
  $P drive.py J3b weights 300000 7 accept --extra /tmp/claude-0/j3/pk/w300k-T6.pkl --seed 83 --cpu 2 --out $O
  $P drive.py J3d learned 1000000 7 accept --extra 10 --seed 85 --cpu 2 --out $O
  $P drive.py J3d learned 100000 7 accept --extra 10 --seed 97 --cpu 2 --out $O
  $P drive.py J3a sdr 100000 7 accept --extra 6 --seed 80 --cpu 2 --out $O
  $P drive.py J3a sdr 10000 12 accept --extra 6 --seed 82 --cpu 2 --out $O
}
lane1 > /tmp/claude-0/j3/runs/accept-lane1.log 2>&1 &
lane2 > /tmp/claude-0/j3/runs/accept-lane2.log 2>&1 &
wait; echo done
