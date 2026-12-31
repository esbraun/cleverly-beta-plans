export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY=/home/user/cleverly-tmle/.venv/bin/python; M=/tmp/x350main/src; X=/tmp/x350lib/src
# job: name which src tree part
one(){ IFS=: read n w t s <<<"$1"; src=$M; [ $w = proto ] && src=$X; TREE=$t PYTHONPATH=$src:. $PY run.py $w hazard $s 30 $n.$s.jsonl 2>$n.$s.err || echo "FAILED $1"; }
export -f one; export PY M X
for s in 770401 770402; do for j in u1:main: u2:main: f1:main:88003 f2:main:88003 fp:proto:88003; do echo $j:$s; done; done | xargs -P4 -I{} bash -c "one {}"; echo FINISHED
