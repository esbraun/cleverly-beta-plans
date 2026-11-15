#!/bin/bash
# X106 K6: commands outside pilot.sh and accept.sh.
#  - pilot2 (comparison plan rev 2.1), run by hand before acceptance:
#      drive.py kern 100000 5 pilot2 --seed 56
#  - bitwise2 (acceptance review M1): untimed bitwise cells re-run with the band's critical value,
#    limits and per-draw critical values in the digest.
set -u
P=/home/user/cleverly-tmle/.venv/bin/python
cd "$(dirname "$0")"
for c in point cluster pub; do $P drive.py $c 10000 1 bitwise2 --seed 69; done
echo bitwise2-done
