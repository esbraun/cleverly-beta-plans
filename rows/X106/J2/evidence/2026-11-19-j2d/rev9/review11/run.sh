export PYTHONPATH=/tmp/claude-0/wt_j2d/src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/home/user/cleverly-tmle/.venv/bin/python
O=/tmp/claude-0/scratch/review11/cold.jsonl
p(){ $PY /tmp/claude-0/scratch/review11/cold.py $O "$1" $2 $3; }
for j in 1 2 4; do p '{"est":"sdr","T":8,"R":2,"folds":7,"H":1}' 20000 $j; done
for j in 1 2 4; do p '{"est":"ltmle_surv","T":8,"R":2,"folds":3,"H":8,"J":2}' 20000 $j; done
for j in 1 4; do p '{"est":"hz_path","T":8,"R":2,"folds":2,"H":8}' 5000 $j; done
for j in 1 4; do p '{"est":"ltmle_eos","T":4,"R":2,"folds":2,"H":1}' 5000 $j; done
for j in 1 2 4; do p '{"est":"sdr","T":8,"R":2,"folds":7,"H":1}' 5000 $j; done
