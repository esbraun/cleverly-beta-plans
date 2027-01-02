# From the folder containing the three lean trees. Use the locked Python environment.
set -e
E=plans/rows/X426/evidence/join
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH=$PWD/tmle/src:$PWD/tmle
for d in base tmle; do
 export PYTHONPATH=$PWD/$d/src:$PWD/$d
 python "$E/red.py" driver/tests/unit/test_policy_ratio_interval.py
 python "$E/side.py" >"$E/$d-side.txt"
 python "$E/joint.py" >"$E/$d-joint.txt"
done
for f in mutations more_mutations pairs routes; do python "$E/$f.py" >"$E/$f.txt"; done
bash "$E/mutate.sh"
bash "$E/parity.sh"
python "$E/count.py"
python "$E/other_limits.py"
for d in tmle driver; do
 PYTHONPATH=$PWD/$d/src:$PWD/$d python "$E/matrix.py" >"$E/$d-matrix.txt"
done
python "$E/join_check.py"
