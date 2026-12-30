# usage: mutants.sh <prototype tree> <scratch folder>; PY names the interpreter
T=$1; W=$2; P=$(cd "$(dirname "$0")" && pwd); PY=${PY:-python}; cd "$W"
 F=src/cleverly/effect_curves.py
run(){ # name old new
 M=$W/mut_$1; mkdir -p $M; cp -r $T/src $M/; $PY - "$M/$F" "$2" "$3" <<'P'
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert s.count(a)==1,(s.count(a),a); open(p,'w').write(s.replace(a,b))
P
 (cd $T; PYTHONPATH=$M/src:$T:$P OMP_NUM_THREADS=1 $PY -m pytest -q --tb=no -p no:cacheprovider --rootdir=$P $P/test_score_units.py 2>&1 | grep -E "FAILED|passed|failed" | sed -E 's/.*::(test_t[0-9]).*/\1/' | sort | uniq -c | tr '\n' ' ' | sed "s/^/$1: /"; echo); rm -rf $M; }
run none "class _Axis(NamedTuple):" "class _Axis(NamedTuple):" &
run nocentre "deviation = away - shift" "deviation = values - values[0]*0; shift = shift" &
run noscale "spread = peak * math.sqrt(float(mass @ (deviation / peak) ** 2))" "spread = 1.0" & wait
run intercept "back = np.array([[1.0, -centre / spread], [0.0, 1.0 / spread]])" "back = np.array([[1.0, 0.0], [0.0, 1.0 / spread]])" &
run curveback "record = replace(record, curve=record.curve @ rows.T, rows=rows)" "record = replace(record, curve=record.curve, rows=rows)" &
run deciding "record = replace(record, curve=record.curve @ rows.T, rows=rows)" "record = replace(record, curve=record.curve @ rows.T)" & wait
run offmass "z = np.full(score.size, deviation[0] / spread)" "z = np.zeros(score.size)" &
run riskraw 'RISK == "attempt" else axis.spread
        if RISK == "attempt":' 'True else axis.spread
        if True:' &
run softplus "small = np.abs(step) < 1.0" "small = np.abs(step) < 0.0" & wait
