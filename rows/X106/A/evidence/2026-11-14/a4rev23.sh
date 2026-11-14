#!/bin/bash
# A4 revision 2.3: fresh pilot (seed 31), then acceptance pairs (seed 32) sized by the 2.2 rule.
D="/home/user/cleverly-tmle/.venv/bin/python drive.py"
$D a4med:20 1000000 5 pilot-r23 --seed 31
$D a4med:20 1000000 15 accept-r23 --seed 32
