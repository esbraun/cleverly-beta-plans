#!/usr/bin/env bash
# Run from the evidence directory with the library source and root on PYTHONPATH.
set -eu
python smoke.py 0 >smoke0.log & first=$!
python smoke.py 1 >smoke1.log & second=$!
wait "$first"
wait "$second"
python power.py >power.txt
