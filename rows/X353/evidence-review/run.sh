# The runs behind independent-plan-review-check.md. Library: cleverly-tmle e5b8b2c1. Copy this folder and ../probes to scratch; probes go to /tmp/x353.
# run.sh <python> [pilots]: about 5 minutes on 4 cores, and 20 more for the pilots
P=$1; export PYTHONWARNINGS=ignore
for f in exact iterated routes held_one small weight0; do echo "## $f"; $P $f.py; done
echo "## weight0 without the repair"; KEEPZERO=0 $P weight0.py
$P identical.py old; $P identical.py new
$P cluster.py 400 1 .1
$P laws5.py st_a.pkl 300 71 2000 .5 1 1 .3 .004 .15,0,0 .15,.4,.4 static
$P laws5.py st_b.pkl 300 73 2000 .5 1 1 .3 .004 .15,0,0 .02,.4,.4 static
$P laws5.py op_w.pkl 300 72 2000 .1 .5 .003 .05 .03 .25 0
ORDER=inverse $P laws5.py op_i.pkl 300 72 2000 .1 .5 .003 .05 .03 .25 0
$P laws5.py op2_w.pkl 400 74 2000 .1 .5 .003 .05 .03 .2 0
ORDER=inverse $P laws5.py op2_i.pkl 400 74 2000 .1 .5 .003 .05 .03 .2 0
$P long.py long6.pkl 100 1 800 6 .3 .5 .08
[ "$2" = pilots ] || exit 0
r(){ f=$1; shift; $P laws5.py pil_$f.pkl 1000 "$@"; }
r swapped 61 2000 .5 .6 .15 .3 .004 0 .4
r unequal 37 2000 .5 .3 .003 .004 .06 .3 .002
r rare 32 2000 .5 .2 .2 .003 .003 .4 .4
r rare_high 33 2000 .5 .15 .15 .003 .003 .5 .5
r rare_mid 34 2000 .5 .15 .15 .003 .003 .25 .25
r primary 31 2000 .5 .05 .05 .004 .004 .3 .3
r rare_low 35 2000 .5 .2 .2 .003 .003 .05 .05
r rare_zero 36 2000 .5 .2 .2 .003 .003 0 0
$P joint.py
