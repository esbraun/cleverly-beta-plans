set -e
E=plans/rows/X426/evidence/join
for d in base driver tmle; do
 for p in parity426 parity399; do
  PYTHONPATH="$PWD/$d/src:$PWD/tmle" python "$E/$p.py" >"$E/$d-$p.txt"
 done
done
