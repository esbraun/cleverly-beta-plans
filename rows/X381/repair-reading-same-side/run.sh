# run.sh TREE SCRIPT ARGS
t=$1; s=$2; shift 2
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/tmp/x:/tmp/$t/src:/tmp/$t timeout 170 /tmp/env/bin/python /tmp/x/$s.py "$@" > /tmp/x/$s$1.$t.txt 2>&1
