set -eu
for d in base tmle;do
 PYTHONPATH="$PWD/$d/src:$PWD/tmle" python "$1/diff46.py" "$d" > "text-$d"
done
diff -U0 text-base text-tmle || test $? = 1
