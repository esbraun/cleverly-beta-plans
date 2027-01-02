set -e
for tree in base tmle; do
  (cd "../$tree"; PYTHONPATH=src:. python "../plans/rows/X428/evidence/build/$1.py") >"../$1-$tree.txt"
done
if [ "$1" = parity ]; then cmp ../parity-{base,tmle}.txt && sha256sum ../parity-{base,tmle}.txt; fi
