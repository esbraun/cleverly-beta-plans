# Run from the parent of the lean checkouts, locked Python on PATH.
set -eu
row=plans/rows/X422
for tree in base tmle; do
    PYTHONPATH=$tree/src:$tree python "$row/evidence/build/compare.py" > "$tree.compare"
done
diff -qr base/src tmle/src
cmp base.compare tmle.compare
sha256sum base.compare tmle.compare
