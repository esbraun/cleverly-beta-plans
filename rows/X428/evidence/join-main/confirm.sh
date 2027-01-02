set -e
for f in x428_mutations mutations more_mutations levels; do
 python "$E/$f.py" >"$f.last"
 cmp "$f.last" "$E/$f.txt"
done
python $E/matrix.py >head.matrix
cmp head.matrix tmle.matrix
python $E/overlap.py >overlap.last
cmp overlap.last $E/overlap.txt
python $E/side.py >head.side
cmp sidebase head.side
python $E/parity399.py >head.tilt
cmp pbase head.tilt
echo 'Mutations, matrix, overlap, levels, ratios and tilt reruns matched'
