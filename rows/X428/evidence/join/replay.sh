# Start in the parent of the three lean worktrees with the locked environment active.
set -eu
E=plans/rows/X428/evidence/join
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export PYTHONPATH="$PWD/tmle/src:$PWD/tmle"
PYTHONPATH="$PWD/base/src:$PWD/side" python "$E/red.py"
python "$E/red.py"
for n in x428_mutations mutations more_mutations; do python "$E/$n.py"; done
bash "$E/parity.sh" "$E"
for d in base side tmle; do
 PYTHONPATH="$PWD/$d/src:$PWD/$d" python "$E/parity399.py" >"$E/${d}399.txt"
 PYTHONPATH="$PWD/$d/src:$PWD/$d" python "$E/matrix.py" >"$E/$d.jsonl"
done
for n in 399 426 428; do
 cmp "$E/base$n.txt" "$E/tmle$n.txt"
 cmp "$E/side$n.txt" "$E/tmle$n.txt"
done
python "$E/compare.py"
python "$E/group_routes.py"
python "$E/routes.py"
bash "$E/smoke.sh"
python "$E/seed_audit.py"
python "$E/search.py" >"$E/candidates.txt"
python "$E/scope.py"
for check in tools required near static; do bash "$E/checks.sh" "$check"; done
