# mut.sh NAME SED : one mutation of the library, the X381 tests on it
m=/tmp/x/m_$1; mkdir -p $m; cp -r /tmp/tm/src $m/src; mkdir -p $m/tests; cp -r /tmp/tm/tests/unit $m/tests/unit; cp /tmp/tm/tests/__init__.py $m/tests/ 2>/dev/null; cp /tmp/tm/tests/*.py $m/tests/ 2>/dev/null
sed -i "$2" $m/src/cleverly/effect_curves.py; cmp -s $m/src/cleverly/effect_curves.py /tmp/tm/src/cleverly/effect_curves.py && echo "$1 NOT APPLIED"
cd /tmp/x/nt; echo "$1: $(PYTHONWARNINGS=ignore PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 PYTHONPATH=$m/src:$m /tmp/env/bin/python -m pytest -q --noconftest -c /dev/null --rootdir=/tmp/x/nt -p no:cacheprovider test_new.py -k 'unequal_weights_leave or directions_of or real_difference_that or tiny_lost or without_design or t15' --tb=no 2>&1 | grep -E 'passed|^FAILED' | sed 's/FAILED test_new.py:://' | cut -c1-110 | tr '\n' ';')"
rm -rf $m
