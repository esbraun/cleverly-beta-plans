set -e
for d in base side tmle; do
 for n in 426 428; do
 PYTHONPATH="$PWD/$d/src:$PWD/$d" python "$1/parity$n.py" >"$1/$d$n.txt"
 done
done
