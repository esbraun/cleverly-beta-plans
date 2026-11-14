"""Remainder proxy sqrt(n) * mean((r_n - r0)(Q0 - Q_n)) / bound with a wrong OLS outcome, oracle bin masses."""
import json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import law, repr_h as R
TR = sys.argv[1] == "1"
R.TRUNC = TR
bound = json.load(open("/tmp/claude-0/fix9-plan/truth.json"))[str(int(TR))][1]
cands = {k: R.CANDIDATES[k] for k in ("S0_step_default", "S1_step_oracleK", "MM_refined20", "MM_hybrid20")}
for n in (2000, 8000, 32000):
    draws = 8 if n < 32000 else 4
    out = {k: [] for k in cands}
    for d in range(draws):
        f = law.draw(n, 4242 * n + d, TR)
        w1, w2, a, y = (f[c].to_numpy(float) for c in ("W1", "W2", "A", "Y"))
        X = np.column_stack([np.ones(n), a, w1, w2])
        beta = np.linalg.lstsq(X, y, rcond=None)[0]
        qerr = law.q0(a, w1, w2) - X @ beta
        rt = R.r_true("shift", a, w1, w2)
        c = law.c_of(w1, w2)
        for k, (grid, dens) in cands.items():
            e = grid(a, n)
            if k == "S1_step_oracleK" and n > 8000:
                out[k].append(float("nan")); continue
            p = R.bin_probs(e, c, TR)
            rn = R.ratio(lambda v: dens(p, e, v), "shift", a)
            out[k].append(float(np.sqrt(n) * np.mean((rn - rt) * qerr) / bound))
    print(json.dumps({"trunc": int(TR), "n": n, **{k: [round(float(np.nanmean(v)), 3), round(float(np.nanstd(v)), 3)] for k, v in out.items()}}), flush=True)
