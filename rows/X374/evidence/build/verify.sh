# Run in the parent of the checkouts, in the locked development environment.
# Provide ROW_DIR, the path of this row relative to the parent.
set -eu
e="$ROW_DIR/evidence/build"
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
export POLARS_MAX_THREADS=1 RAYON_NUM_THREADS=1 MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
export PYTHONPATH=tmle/src:tmle
python "$e/mutations.py"
for d in base tmle; do
    PYTHONHASHSEED=0 PYTHONPATH="$d/src:$d:$ROW_DIR/probes" python "$e/compare.py" >"$d.txt"
    PYTHONPATH="$d/src:$d" python "$e/retarget.py" >"retarget-$d.txt"
done
cmp base.txt tmle.txt
cmp retarget-base.txt retarget-tmle.txt
for script in routes readers panel; do
    PYTHONPATH="tmle/src:tmle:$ROW_DIR/probes" python "$e/$script.py"
done
python "$e/registry.py"
cd tmle
export PYTHONPATH=src:.
python "../$e/docs_check.py" --base HEAD --worktree --body-file "../$e/body.md"
for f in $(git diff --name-only -- docs); do python -m tests.prose --path "$f"; done
