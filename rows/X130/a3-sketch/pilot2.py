"""A3 pilot sketch, round 2: cross-fitted e~ (10 folds) and CV-log-loss selection."""
import os
import sys, json, time, warnings
sys.path.insert(0, os.environ.get("CLEVERLY_TMLE", "/home/user/cleverly-tmle"))
import numpy as np
from sklearn.model_selection import StratifiedKFold
from sklearn.metrics import log_loss
from pilot import propensity_model, COLS, CLIP
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler, PolynomialFeatures
from tests.studies import _learner_assessment_laws as L
warnings.simplefilter("ignore")
LIB = ("main", "pairwise", "spline", "hgb")

def make(kind, seed):
    if kind == "hgb":
        return HistGradientBoostingClassifier(early_stopping=True, random_state=seed)
    if kind == "spline":
        return make_pipeline(SplineTransformer(n_knots=5, degree=3), LogisticRegressionCV(max_iter=2000))
    if kind == "pairwise":
        return make_pipeline(StandardScaler(), PolynomialFeatures(2, interaction_only=True, include_bias=False), LogisticRegression(C=100.0, max_iter=5000))
    if kind == "main":
        return LogisticRegression(max_iter=2000)

def crossfit(real, seed, K=10):
    X = real[COLS].to_numpy(float); A = real["A"].to_numpy(int)
    folds = list(StratifiedKFold(K, shuffle=True, random_state=seed).split(X, A))
    out = {}
    for kind in LIB:
        p = np.empty(len(A))
        for tr, te in folds:
            p[te] = make(kind, seed).fit(X[tr], A[tr]).predict_proba(X[te])[:, 1]
        out[kind] = (np.clip(p, *CLIP), log_loss(A, np.clip(p, 1e-6, 1 - 1e-6)))
    best = min(LIB, key=lambda k: out[k][1])
    out["selected"] = out[best]
    return out, best

def main(law, pipeline, kinds, samples, R, out):
    tau = 1.25 if law == "L1" else 0.0
    with open(out, "a") as fh:
        for s in samples:
            real = L.draw_law(law, 1000, s, slope=0.5)
            props, best = crossfit(real, s)
            X = real[COLS].to_numpy(float)
            g0 = L.propensity(X[:, :4], X[:, 4:])
            losses = {k: round(v[1], 4) for k, v in props.items()}
            for kind in kinds:
                e = props[kind][0]
                rmse_g0 = float(np.sqrt(np.mean((e - np.clip(g0, *CLIP)) ** 2)))
                rng = np.random.default_rng([s, LIB.index(kind) if kind in LIB else 9, 11])
                t0 = time.time(); rows = []
                for r in range(R):
                    a = (rng.random(len(e)) < e).astype(float)
                    f = real.copy(); f["A"] = a; f["Y"] = real["Y"].to_numpy() + tau * a
                    res = L.fit(law, pipeline, f, int(s * 10000 + r))["ate"]
                    rows.append((float(res.psi), float(res.std_error)))
                psi = np.array([x[0] for x in rows]); se = np.array([x[1] for x in rows])
                st = L.status(psi, se, tau)
                rec = dict(law=law, pipeline=pipeline, sample=s, kind=kind, best=best, losses=losses,
                           rmse_g0=rmse_g0, R=R, tau=tau, secs=time.time() - t0,
                           psi=psi.tolist(), se=se.tolist(), **st)
                fh.write(json.dumps(rec) + "\n"); fh.flush()
                print(law, pipeline, s, kind, best, losses, round(rmse_g0,3), {k: round(v, 3) for k, v in st.items()}, round(time.time()-t0,1), flush=True)

if __name__ == "__main__":
    law, pipeline, kinds, samples, R, out = sys.argv[1], sys.argv[2], sys.argv[3].split(","), [int(x) for x in sys.argv[4].split(",")], int(sys.argv[5]), sys.argv[6]
    main(law, pipeline, kinds, samples, R, out)
