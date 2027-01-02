set -eu
E=plans/rows/X428/evidence/join-main
for pair in 'before x428 old428' 'base mar_hidden old426' 'tmle x428 new428' 'tmle mar_hidden new426'; do
 set -- $pair
 PYTHONPATH=$PWD/$1/src:$PWD/$1 python $E/smoke.py "$2" >"$3"
done
python $E/compare.py
for d in base tmle; do
 export PYTHONPATH=$PWD/$d/src:$PWD/$d
 python $E/side.py >$d.side
 python $E/parity399.py >$d.tilt
done
cmp base.side tmle.side
cmp base.tilt tmle.tilt
for f in x428_mutations mutations more_mutations levels group_routes overlap; do python $E/$f.py; done
(cd tmle && python ../$E/artifact.py)
bash $E/checks.sh
