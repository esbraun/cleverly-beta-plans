"""A3 pilot sketch: outcome-real treatment plasmode (design B).

Keep each real sample's (W, Y) rows once; draw A~ ~ Bern(e~(W)) fresh per replicate;
Y~ = Y + tau * A~ (tau = 1.25 on L1, 0 on L2). Truth = tau exactly (conditional on the sample).
"""
import os
import sys, json, time, warnings
sys.path.insert(0, os.environ.get("CLEVERLY_TMLE", "/home/user/cleverly-tmle"))
import numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import SplineTransformer, StandardScaler, PolynomialFeatures
from tests.studies import _learner_assessment_laws as L
warnings.simplefilter("ignore")
COLS = list(L.COVARIATES)
CLIP = (0.025, 0.975)

def propensity_model(kind, X, A, seed):
    if kind == "hgb":
        m = HistGradientBoostingClassifier(early_stopping=True, random_state=seed)
    elif kind == "spline":
        m = make_pipeline(SplineTransformer(n_knots=5, degree=3), LogisticRegressionCV(max_iter=2000))
    elif kind == "pairwise":
        m = make_pipeline(StandardScaler(), PolynomialFeatures(2, interaction_only=True, include_bias=False), LogisticRegression(C=100.0, max_iter=5000))
    elif kind == "main":
        m = LogisticRegression(max_iter=2000)
    else:
        raise ValueError(kind)
    m.fit(X, A)
    return m.predict_proba(X)[:, 1]

def etilde(kind, frame, seed):
    X = frame[COLS].to_numpy(float); A = frame["A"].to_numpy(int)
    if kind == "oracle":
        e = L.propensity(X[:, :4], X[:, 4:])
    else:
        e = propensity_model(kind, X, A, seed)
    return np.clip(e, *CLIP)

def main(law, pipeline, kinds, samples, R, out):
    tau = 1.25 if law == "L1" else 0.0
    with open(out, "a") as fh:
        for s in samples:
            real = L.draw_law(law, 1000, s, slope=0.5)
            for kind in kinds:
                e = etilde(kind, real, s)
                rng = np.random.default_rng([s, hash(kind) % 1000, 7])
                t0 = time.time()
                rows = []
                for r in range(R):
                    a = (rng.random(len(e)) < e).astype(float)
                    f = real.copy(); f["A"] = a; f["Y"] = real["Y"].to_numpy() + tau * a
                    res = L.fit(law, pipeline, f, int(s * 10000 + r))["ate"]
                    rows.append((float(res.psi), float(res.std_error)))
                psi = np.array([x[0] for x in rows]); se = np.array([x[1] for x in rows])
                st = L.status(psi, se, tau)
                rec = dict(law=law, pipeline=pipeline, sample=s, kind=kind, R=R, tau=tau,
                           secs=time.time() - t0, e_min=float(e.min()), e_max=float(e.max()),
                           psi=psi.tolist(), se=se.tolist(), **st)
                fh.write(json.dumps(rec) + "\n"); fh.flush()
                print(law, pipeline, s, kind, {k: round(v, 3) for k, v in st.items()}, round(time.time()-t0,1), flush=True)

if __name__ == "__main__":
    law, pipeline, kinds, samples, R, out = sys.argv[1], sys.argv[2], sys.argv[3].split(","), [int(x) for x in sys.argv[4].split(",")], int(sys.argv[5]), sys.argv[6]
    main(law, pipeline, kinds, samples, R, out)
