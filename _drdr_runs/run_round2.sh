#!/bin/bash
# Round 2 of _drdr_sim.py, 4 processes. --start offsets keep seeds disjoint from round 1.
cd /c/Users/erics/Documents/Projects/cleverly-beta-plans
export PYTHONPATH="C:/Users/erics/AppData/Local/Temp/drtmle-dr-verify/src"
PY=/c/Users/erics/Documents/Projects/cleverly-tmle-beta-rrunner/.venv/Scripts/python.exe
run() { $PY _drdr_sim.py run $1 $2 $3 _drdr_runs/$1_n$2$4.csv --procs 4 --start ${5:-0}; }
run qwrong_ghgbcf 1000 400
run qwrong_ghgbcf 4000 400
run qwrong_ghgbcf 16000 200
run qslow2_gwrong2 1000 400
run qslow2_gwrong2 4000 400
run qslow2_gwrong2 16000 300
run qwrong_gglm 16000 600 _b 400
run qwrong_gslow 16000 300 _b 300
run qwrong_gknown 4000 600 _b 400
run qwrong_gknown 16000 400
run qwrong_gglmcf 4000 400
echo ALL_DONE
