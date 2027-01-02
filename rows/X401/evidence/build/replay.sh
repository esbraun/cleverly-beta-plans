# From the common parent, with locked dev dependencies active.
set -eu
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
row=plans/rows/X401
e=$row/evidence/build
for tree in base tmle; do
    export PYTHONPATH=$PWD/$tree/src:$PWD/$tree
    python "$e/sweep.py" "$tree" >"$tree.jsonl"
    python "$e/options.py" "$tree" >"$tree.txt"
    if grep -q 'ERROR' "$tree.txt"; then exit 1; fi
done
python "$e/compare.py" base.jsonl tmle.jsonl
cmp base.txt tmle.txt
python "$e/mutations.py"
python "$e/cluster.py"
python "$e/derived.py"
python "$row/probes/studies.py"
python "$e/filter.py" smoke
