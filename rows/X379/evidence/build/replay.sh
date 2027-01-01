# From the common parent of the two pinned worktrees and plans, with the locked environment active.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 POLARS_MAX_THREADS=1
row=plans/rows/X379
ev=$row/evidence/build
export PYTHONPATH="$PWD/tmle/src:$PWD/tmle:$PWD/$row/probes"
python "$row/probes/registry_scan.py"
python "$ev/standing.py"
python "$ev/mutations.py"
OPENBLAS_CORETYPE=Haswell python "$ev/parents.py"
for pair in panel baseline curves options; do
    tree=tmle
    if [ "$pair" = baseline ]; then tree=base; fi
    for core in Haswell Sandybridge; do
        echo "$core"
        OPENBLAS_CORETYPE=$core PYTHONPATH="$PWD/$tree/src:$PWD/$tree:$PWD/$row/probes" python "$ev/$pair.py"
    done >"$pair.log"
done
for suite in parity more; do
    for core in Haswell Sandybridge; do
        for tree in base tmle; do
            OPENBLAS_CORETYPE=$core PYTHONPATH="$PWD/$tree/src:$PWD/$tree:$PWD/$row/probes" python "$ev/$suite.py" >"$suite-$tree-$core.log"
        done
    done
done
python "$ev/compare.py" Haswell Sandybridge
python "$ev/compare_more.py"
