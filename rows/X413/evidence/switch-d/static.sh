# From the directory containing both checkouts, using the locked interpreter.
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
(cd tmle; export PYTHONPATH=$PWD/src:$PWD; time CLEVERLY_TEST_TIER=static pytest -q -n 2 --dist loadgroup tests/unit --tb=short) >static.log 2>&1
grep '^FAILED ' static.log | cut -d' ' -f2 >failed
if test -s failed; then
    (cd base; export PYTHONPATH=$PWD/src:$PWD; time pytest -q --tb=short $(cat ../failed)) >base.log 2>&1
fi
# Once verify.sh produces readers.log, compare only failing nodes from those checks.
if test -f readers.log; then
    grep '^FAILED ' readers.log | cut -d' ' -f2 >failedreaders
    if test -s failedreaders; then
        (cd base; export PYTHONPATH=$PWD/src:$PWD; time pytest -q --tb=short $(cat ../failedreaders)) >basereaders.log 2>&1
    fi
fi
