export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export DRCLF_OUT=/tmp/claude-0/fix9-review31/drclf_logit.jsonl
PY=/home/user/cleverly-tmle/.venv/bin/python
for law in T G; do
  $PY drclf.py $law 2000 0:40 logitsteps >> $DRCLF_OUT
  $PY drclf.py $law 8000 0:30 logitsteps >> $DRCLF_OUT
  $PY drclf.py $law 32000 0:10 logitsteps >> $DRCLF_OUT
done
echo done >> /tmp/claude-0/fix9-review31/run_logit.done
