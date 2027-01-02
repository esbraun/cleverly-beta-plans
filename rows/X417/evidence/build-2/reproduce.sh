# Parent of the checkouts, with the locked environment on PATH.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
E=plans/rows/X417/evidence/build-2
for tree in base tmle; do
    for entry in pairs: bits:-bits orders:-orders options:-options screen:-screen allorders:-all refusals:-refusals geometry:-geometry; do
        (cd "$tree"; PYTHONPATH=src:. python "../$E/${entry%:*}.py") >"$E/$tree${entry#*:}.txt"
    done
done
for suffix in bits geometry refusals; do cmp "$E/base-$suffix.txt" "$E/tmle-$suffix.txt"; done
for check in check ordercheck optioncheck screencheck allcheck; do python "$E/$check.py"; done
(cd base; PYTHONPATH=src:. python -W ignore "../$E/red.py")
(cd tmle; PYTHONPATH=src:. python -W ignore "../$E/mutate.py"; python "../$E/records.py"; python "../$E/unresolved.py")
