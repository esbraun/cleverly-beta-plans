cd "$(dirname "$0")/.."
export PYTHONPATH=/home/user/cleverly-tmle/src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
for f in pilot/*.json; do
  b=$(basename $f .json)
  /home/user/cleverly-tmle/.venv/bin/python child.py traced 20000 pilot/$b.jsonl @$f > pilot/$b.log 2>&1 &
  sleep 2
done
wait
