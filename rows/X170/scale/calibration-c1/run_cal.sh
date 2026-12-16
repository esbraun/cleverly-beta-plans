cd /tmp/x136c/x170
for cell in "2000 10 2" "4000 10 2" "8000 10 2" "4000 10 1" "12000 10 2"; do
  OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=/home/user/x170/src timeout 3000 /home/user/cleverly-tmle/.venv/bin/python x170_cal.py $cell 2>/dev/null | tail -1 >> cal.jsonl
done
