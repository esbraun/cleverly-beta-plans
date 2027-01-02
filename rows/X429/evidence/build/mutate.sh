set -eu
i=tmle/src/cleverly/estimators/iptw.py
cp "$i" original.py
trap 'cp original.py "$i"' EXIT
for mutation in input output; do
    if [ "$mutation" = input ]; then
        sed 's/g, h \/ d, weights/g, h, weights/' original.py >"$i"
    else
        sed 's/fluctuation.epsilon, dtype=float) \/ d/fluctuation.epsilon, dtype=float)/' original.py >"$i"
    fi
    (cd tmle && python -m pytest -q -n 0 --tb=short tests/unit/test_adaptive_iptw_exact.py -k test_iptw_tilt) >"$mutation.log" 2>&1 && exit 2
    grep '^FAILED' "$mutation.log"
    tail -1 "$mutation.log"
    cp original.py "$i"
done
