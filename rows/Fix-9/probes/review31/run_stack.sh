export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export DRCLF_OUT=/tmp/claude-0/fix9-review31/drclf_stack.jsonl
PY=/home/user/cleverly-tmle/.venv/bin/python
$PY drclf.py T 2000 0:6 steps >> $DRCLF_OUT
$PY drclf.py T 8000 0:3 steps >> $DRCLF_OUT
$PY drclf.py G 2000 0:6 steps >> $DRCLF_OUT
$PY drclf.py G 8000 0:2 steps >> $DRCLF_OUT
echo done >> /tmp/claude-0/fix9-review31/run_stack.done
