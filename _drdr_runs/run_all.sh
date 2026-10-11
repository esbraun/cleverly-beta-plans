#!/bin/bash
# Driver for _drdr_sim.py (cubic-polynomial reductions); cells in priority order. 4 processes.
cd /c/Users/erics/Documents/Projects/cleverly-beta-plans
export PYTHONPATH="C:/Users/erics/AppData/Local/Temp/drtmle-dr-verify/src"
PY=/c/Users/erics/Documents/Projects/cleverly-tmle-beta-rrunner/.venv/Scripts/python.exe
run() { $PY _drdr_sim.py run $1 $2 $3 _drdr_runs/$1_n$2.csv --procs 4; }
run qwrong_gglm 1000 1000
run qwrong_gslow 1000 600
run qglm_gwrong 1000 1000
run qwrong_gglm 4000 1000
run qwrong_gslow 4000 600
run qglm_gwrong 4000 1000
run qwrong_gglm 16000 400
run qwrong_gslow 16000 300
run qglm_gwrong 16000 400
run qwrong_ghgb 1000 400
run qwrong_ghgb 4000 400
run qwrong_ghgb 16000 200
run qslow_gwrong 1000 400
run qslow_gwrong 4000 400
run qslow_gwrong 16000 200
run qwrong_gknown 1000 400
run qwrong_gknown 4000 400
echo ALL_DONE
