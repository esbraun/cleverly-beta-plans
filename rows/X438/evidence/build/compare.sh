E=plans/rows/X438/evidence/build
for t in base tmle; do
PYTHONPATH=$PWD/$t/src:$PWD/$t python "$E/compare.py" >"$E/$t.txt" || exit 1
done
diff -U0 "$E"/{base,tmle}.txt >"$E/changes.txt"
