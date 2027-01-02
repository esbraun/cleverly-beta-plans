set -eu
e=plans/rows/X426/evidence/build-2
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
for tree in 6773ab0c 77aa2aa2 base; do
 PYTHONPATH=$PWD/$tree/src:$PWD/base python "$e/join.py" >"$e/$tree.txt"
done
for tree in base tmle; do
 PYTHONPATH=$PWD/$tree/src:$PWD/$tree python "$e/parity.py" >"$e/parity-$tree.txt"
done
diff "$e/parity-base.txt" "$e/parity-tmle.txt"
for tree in 6773ab0c tmle; do
 PYTHONPATH=$PWD/$tree/src:$PWD/tmle python "$e/benchmark.py" >"$e/bench-$tree.txt"
done
export PYTHONPATH=$PWD/tmle/src:$PWD/tmle
for f in routes combined cde mutations more_mutations laws folds transport seed-audit count; do
 python "$e/$f.py" >"$e/$f.txt"
done
PYTHONPATH=$PWD/base/src:$PWD/tmle python "$e/laws.py" >"$e/red-laws.txt"
python "$e/search.py" >hits.txt
python "$e/inventory.py"
python -m tests.studies.mar_hidden smoke
