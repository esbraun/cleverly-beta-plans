# Start beside the two lean worktrees in the locked environment.
set -eu
E=plans/rows/X442/evidence/build
T=tests/unit/test_drtmle_flexible.py
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0
for tree in base tmle; do
    export PYTHONPATH="$PWD/$tree/src:$PWD/$tree"
    python "$E/compare.py" "tmle/$T"
    python "$E/routes.py" "tmle/$T"
done
python "$E/audit.py"
python -W ignore "$E/pair.py"
cd tmle
pytest -q "$T" -k 'unused_arm_weight or narrow_arm_bootstrap or fold_arm_weight or needed_arm_weight or absent_arm_in_stratum'
python "../$E/mutate.py"
python "../$E/studies.py"
python "../$E/impact.py" --base f001187cbed6cd4d09001d1c7d514eac461021a9 --worktree --body-file "../$E/release.md"
for page in docs/technical-reference/point-treatment-tmle.md docs/technical-reference/dr-tmle/index.md docs/technical-reference/dr-tmle/supported-estimands.md; do
    python -m tests.prose --path "$page"
done
