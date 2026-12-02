import sys, numpy as np, warnings
sys.path.insert(0, "/home/user/cleverly-tmle"); warnings.simplefilter("ignore")
from tests.studies import deep_ltmle_crossfit as study
from tests.studies import deep_ltmle_crossfit_pilot as pilot
from tests.studies.fractional_glm import QuasiBinomialGLM
from sklearn.preprocessing import PolynomialFeatures, StandardScaler
from sklearn.pipeline import make_pipeline
rep = int(sys.argv[1]); deg = int(sys.argv[2]) if len(sys.argv) > 2 else 2
frame = study.sample(study.PRIMARY_N, pilot.pilot_seed(rep)); n = len(frame)
law, noise = study.law_q(frame)
W = frame[["W1","W2","W3"]].to_numpy()
L = frame[[f"L{t}" for t in range(1,6)]].to_numpy(); A = frame[[f"A{t}" for t in range(1,6)]].to_numpy()
C = frame[[f"C{t}" for t in range(1,6)]].to_numpy(); Y = frame[[f"Y{t}" for t in range(1,6)]].to_numpy()
h = study.HORIZONS.index(5)
for r, (label, arm) in enumerate(study.REGIMENS.items()):
    # at risk at t under r: reached t (A_t observed) and followed r before t
    reached = ~np.isnan(A); follow_before = np.ones(n, bool); atrisk = []; fol = []
    for t in range(5):
        atrisk.append(reached[:, t] & follow_before)
        f = atrisk[t] & (A[:, t] == arm) & (C[:, t] == 1)
        fol.append(f)
        follow_before = follow_before & (~reached[:, t] | (A[:, t] == arm))
    Qnext = None; errs = []; bias = []
    preds = [None]*5
    for t in range(4, -1, -1):
        X = np.column_stack([W, L[:, t]])
        if t == 4: z = Y[:, t]
        else:
            z = np.where(fol[t] & ~np.isnan(Y[:, t]), np.nan_to_num(Y[:, t]) + (1 - np.nan_to_num(Y[:, t])) * np.nan_to_num(preds[t+1]), np.nan)
        rows = fol[t] & np.isfinite(z)
        m = make_pipeline(PolynomialFeatures(deg, include_bias=False), StandardScaler(), QuasiBinomialGLM()).fit(X[rows], z[rows])
        p = np.full(n, np.nan); ok = atrisk[t] & np.isfinite(L[:, t]); p[ok] = m.predict(X[ok]) if hasattr(m, "predict") else None
        preds[t] = p
        cells = np.isfinite(law[r, h, :, t])
        sq = (p[cells] - law[r, h, cells, t])**2 - noise[r, h, cells, t]
        errs.append(round(float(np.sqrt(max(np.nanmean(sq), 0))), 3)); bias.append(round(float(np.nanmean(p[cells] - law[r, h, cells, t])), 3))
    print(label, "deg", deg, "h5 rmse by node", errs[::-1], "bias", bias[::-1])
