#!/bin/bash
# Runs every X46 part in RUNBOOK order; a finished part fits nothing on rerun.
export X46_DECLARED=ce0c8018cca14931fe8378a0ca6344f0d47cc552
cd /home/claude/cleverly-beta-plans/_x46/run
run() { echo "[seq $(date -u +%FT%TZ)] start $*"; python3 x46run.py chunk "$@"; rc=$?; echo "[seq $(date -u +%FT%TZ)] end $* rc=$rc"; [ $rc -eq 0 ] || exit $rc; }
for p in primary calibration_d calibration_s calibration_c calibration_m rate_2000 rate_8000 rate_32000 stability_d stability_i; do run --part $p; done
run --part ipsi_primary --first 800; run --part ipsi_primary
for k in 1200 2400 3600 4800; do run --part calibration_i --first $k; done
run --part calibration_i
echo "[seq $(date -u +%FT%TZ)] ALL PARTS DONE"
