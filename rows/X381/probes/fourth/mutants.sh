# usage: mutants.sh <trial tree> <scratch folder>; PY names the interpreter
T=$1; W=$2; P=$(cd "$(dirname "$0")" && pwd); PY=${PY:-python}; cd "$W"
F=src/cleverly/effect_curves.py
run(){ # name, then pairs of old and new text
 N=$1; shift; M=$W/mut_$N; mkdir -p $M; cp -r $T/src $M/; $PY - "$M/$F" "$@" <<'P' || return
import sys; p,*e=sys.argv[1:]; s=open(p).read()
for a,b in zip(e[::2],e[1::2]):
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
open(p,'w').write(s)
P
 (cd $T; PYTHONPATH=$M/src:$T:$P OMP_NUM_THREADS=1 $PY -m pytest -q --tb=no -p no:cacheprovider --rootdir=$P $P/test_score_units.py 2>&1 | grep -E "FAILED|passed|failed" | sed -E 's/.*::(test_t[0-9]+).*/\1/' | sort | uniq -c | tr '\n' ' ' | sed "s/^/$N: /"; echo); rm -rf $M; }
ROWS='record = replace(record, curve=record.curve @ rows.T, rows=rows)'
run none "class _Axis(NamedTuple):" "class _Axis(NamedTuple):" &
run nocentre "deviation = values - centre" "deviation = values * 1.0" "back = np.array([[1.0, -centre / spread]" "back = np.array([[1.0, 0.0]" &
run noscale "spread = peak * math.sqrt(float(mass @ (deviation / peak) ** 2))" "spread = 1.0" & wait
run intercept "back = np.array([[1.0, -centre / spread], [0.0, 1.0 / spread]])" "back = np.array([[1.0, 0.0], [0.0, 1.0 / spread]])" &
run curveback "$ROWS" "record = replace(record, curve=record.curve, rows=rows)" &
run deciding "$ROWS" "record = replace(record, curve=record.curve @ rows.T)" & wait
run swapped "rows[own, own] = axis.back" "rows[own, own] = axes[-1 - index].back" &
run nomask "MASK = True" "MASK = False" &
run nofill "return _Axis(np.where(on, score, values[0]), z, centre, spread, back)" "return _Axis(score, np.where(on, z, (score - centre) / spread), centre, spread, back)" & wait
run riskraw 'RISK == "attempt" else axis.spread
        if RISK == "attempt":' 'True else axis.spread
        if True:' &
run softplus "small = np.abs(step) < 1.0" "small = np.abs(step) < 0.0" &
run lastrank 'full = widest[0] if FALL == "new" else int(span["rank"])' 'full = int(span["rank"])' & wait
run label "NEGLIGIBLE = 1e-8" "NEGLIGIBLE = 0.0" &
run pairloss "gap = s - z
" "gap = (s + 1.0) - (z + 1.0)
" &
run pairsize "np.eye(record.curve.shape[1])[-1] * pair_loading.size" "np.eye(record.curve.shape[1])[-1]" & wait
run paircurve "own = record.curve[:, -1] * pair_loading.size" "own = record.curve[:, 0] - record.curve[:, 3]" &
run eight "_ROUNDINGS: Final = 16.0" "_ROUNDINGS: Final = 8.0" &
run bound "_LARGEST_SCORE: Final = 1e30" "_LARGEST_SCORE: Final = 1e31" &
run twocolumns "plug_in, reads = plug_in / peaks, whole[:, ::3] * peaks" "plug_in, reads = plug_in / peaks, whole[:, ::3] * peaks; reads = twocolumns(reads, peaks, pair)" "class _Axis(NamedTuple):" "def twocolumns(reads, peaks, pair):
    if pair is not None:
        reads = reads.copy(); reads[3] = 0.0; reads[3, 0] = peaks[0]; reads[3, 2] = -pair.size * peaks[2]
    return reads


class _Axis(NamedTuple):" &
run nopeaks "peaks = np.where(peaks > 0.0, peaks, 1.0)" "peaks = np.ones_like(peaks)" &
run oldbound "_REDUCED_SPAN_BOUND: Final = 3e-3" "_REDUCED_SPAN_BOUND: Final = 1e-3" & wait
run onestepraw 's, phi = axis.raw, np.column_stack([np.ones(n), axis.z])' 's, phi = axis.raw, np.column_stack([np.ones(n), axis.raw])' "        beta = axis.back @ beta
" "" &
run pairline "_PAIR_OUTSIDE_BOUND: Final = 1e-2" "_PAIR_OUTSIDE_BOUND: Final = np.inf" &
run lostline "_PAIR_ERROR_BOUND: Final = 2e-2" "_PAIR_ERROR_BOUND: Final = np.inf" & wait
run lostmean "(abs(mean) + 2.0 * error(lost - mean))" "(2.0 * error(lost - mean))" &
run lostnoise "(abs(mean) + 2.0 * error(lost - mean))" "abs(mean)" &
run lostrows "                    n=n,
                    cluster=data.cluster,
                    inference=inference,  # type: ignore[arg-type]" "                    n=n,
                    cluster=None,
                    inference=inference,  # type: ignore[arg-type]" & wait
run lostdesign "                if data.replicates is None:
                    return float(item.plugin_std_error)" "                if True:
                    return float(item.plugin_std_error)" & wait
F=src/cleverly/study.py
run curveallrows "np.allclose(score[on], curve[on])" "np.allclose(score, curve)" & wait
