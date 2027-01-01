# Seven faults planted in copies of the source. Run from the cleverly-tmle root.
set -u
T="tests/unit/test_restricted_mean_estimand.py tests/unit/test_interval_reference.py"
i=0
run(){ # name file old new
 d=/tmp/mut_$1; rm -rf $d; mkdir -p $d; cp -r src/cleverly $d/cleverly
 python3 - "$d/cleverly/inference/$2" "$3" "$4" <<'P'
import sys; p,a,b=sys.argv[1:]; s=open(p).read(); assert a in s,a; open(p,'w').write(s.replace(a,b))
P
 PYTHONPATH=$d:. timeout 110 .venv/bin/python -m pytest -q -n 0 -k test_spacing -p no:cacheprovider $T 2>&1 | tail -1 | sed "s/^/$1: /"; rm -rf $d; }
run div influence.py "variance = self._default_variance() / self._unit**2" "variance = self._default_variance()" &
run hid influence.py "hidden_variance(one, zero, self.alpha) * self._unit**2" "hidden_variance(one, zero, self.alpha)" &
run kept influence.py "if kept is not None and abs(variance - kept) <= 1e-12 * kept:" "if kept is not None:" &
run sign results.py "first, second = inputs if pair_weight > 0 else reversed(inputs)" "first, second = inputs" &
wait
run grid influence.py "self.inference_value - self._unit * np.sqrt" "self.inference_value - np.sqrt" &
run novar results.py "_unit_variance=unit_variance)" ")" &
run cancel results.py "curve = _pair_weight * (curves[0] - curves[1])" "curve = np.column_stack(curves) @ np.array([_pair_weight, -_pair_weight])" &
wait
