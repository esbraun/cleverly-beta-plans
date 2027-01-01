set -eu
row=plans/rows/X372
e=$row/evidence/build
export PYTHONPATH=tmle/src:tmle OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python "$e/count.py"
python "$e/mutations.py"
python "$e/oracle.py"
python "$e/light.py"
PYTHONPATH=$PYTHONPATH:$row/probes python "$e/rare.py"
python "$e/routes.py"
PYTHONPATH=base/src:base python "$e/routes.py" strata
for t in base tmle; do
    PYTHONPATH=$t/src:$t python "$e/compare.py" >"$t.log"
done
cmp base.log tmle.log
sha256sum base.log tmle.log
