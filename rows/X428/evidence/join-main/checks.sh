set -eu
E=plans/rows/X428/evidence/join-main
export PYTHONPATH=$PWD/tmle/src:$PWD/tmle
for d in base before tmle; do
 PYTHONPATH=$PWD/$d/src:$PWD/$d python $E/matrix.py >$d.matrix
done
python $E/matrix_check.py >$E/matrix.txt
