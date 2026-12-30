# sweep.sh OUTDIR SEED0 REPS SLICES < cells ("law n V ev [fold|pooled] [estimands]" a line); four processes
out=$1; s0=$2; R=$3; K=$4; mkdir -p $out; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; PY=${PY:-python}
while read -r l n V ev sc ks; do for k in $(seq 0 $((K-1))); do
  echo $l $n $V $ev $((s0+k*R/K)) $((R/K)) $out/$l-$n-$V-$ev-${sc:-fold}-$k.jsonl ${sc:-fold} ${ks:-ate}; done; done | xargs -P 4 -L 1 $PY pieces.py
