"""Round 3: imputed-counterfactual outcome (continuous, L1): Y~(a) = Y + (a - A) * tau_hat,
tau_hat constant = mean of a cross-fitted HGB T-learner CATE; A~ from the selected cross-fitted e~."""
import os
import sys, json, time, warnings
sys.path.insert(0, os.environ.get("CLEVERLY_TMLE", "/home/user/cleverly-tmle"))
import numpy as np
from sklearn.model_selection import KFold
from sklearn.ensemble import HistGradientBoostingRegressor
from pilot2 import crossfit, COLS
from tests.studies import _learner_assessment_laws as L
warnings.simplefilter("ignore")

def tau_hat(real, seed, K=10):
    X = real[COLS].to_numpy(float); A = real["A"].to_numpy(int); Y = real["Y"].to_numpy(float)
    cate = np.empty(len(A))
    for tr, te in KFold(K, shuffle=True, random_state=seed).split(X):
        m = {a: HistGradientBoostingRegressor(random_state=seed).fit(X[tr][A[tr] == a], Y[tr][A[tr] == a]) for a in (0, 1)}
        cate[te] = m[1].predict(X[te]) - m[0].predict(X[te])
    return float(cate.mean())

law, pipeline, samples, R, out = sys.argv[1], sys.argv[2], [int(x) for x in sys.argv[3].split(",")], int(sys.argv[4]), sys.argv[5]
with open(out, "a") as fh:
    for s in samples:
        real = L.draw_law(law, 1000, s, slope=0.5)
        props, best = crossfit(real, s)
        e = props["selected"][0]
        th = tau_hat(real, s)
        A = real["A"].to_numpy(float); Y = real["Y"].to_numpy(float)
        rng = np.random.default_rng([s, 33]); t0 = time.time(); rows = []
        for r in range(R):
            a = (rng.random(len(e)) < e).astype(float)
            f = real.copy(); f["A"] = a; f["Y"] = Y + (a - A) * th
            res = L.fit(law, pipeline, f, int(s * 10000 + r))["ate"]
            rows.append((float(res.psi), float(res.std_error)))
        psi = np.array([x[0] for x in rows]); se = np.array([x[1] for x in rows])
        st = L.status(psi, se, th)
        fh.write(json.dumps(dict(law=law, pipeline=pipeline, sample=s, kind="imputed-const", best=best, tau=th, R=R, secs=time.time()-t0, psi=psi.tolist(), se=se.tolist(), **st)) + "\n")
        print(law, pipeline, s, best, round(th, 3), {k: round(v, 3) for k, v in st.items()}, round(time.time()-t0, 1), flush=True)
