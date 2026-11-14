import warnings, numpy as np
warnings.simplefilter("ignore")
from scipy.special import expit
from tests.studies import fractional_glm as fg
from tests.studies import few_cluster_crossfit_properties as P
orig = fg.QuasiBinomialGLM.fit
log = []
def fit(self, X, y, sample_weight=None):
    try:
        return orig(self, X, y, sample_weight)
    except RuntimeError:
        X = np.asarray(X, float); y = np.asarray(y, float).ravel()
        w = np.ones_like(y) if sample_weight is None else np.asarray(sample_weight, float).ravel()
        d = np.column_stack([np.ones(len(X)), X]); m = np.average(y, weights=w)
        b = np.zeros(d.shape[1]); b[0] = np.log(np.clip(m,1e-8,1-1e-8)/np.clip(1-m,1e-8,1))
        for _ in range(self.max_iter):
            f = expit(d @ b); v = np.clip(f*(1-f), 1e-10, None)
            z = d @ b + (y - f)/v; r = np.sqrt(w*v)
            b = np.linalg.lstsq(d*r[:,None], z*r, rcond=None)[0]
        pos = w > 0; f = expit(d @ b)
        binary = np.all(np.isin(y[pos], (0.0, 1.0)))
        log.append((binary, float(np.max(np.abs(y[pos]-f[pos])))))
        raise
fg.QuasiBinomialGLM.fit = fit
for s in map(int, open('/home/user/cleverly-beta-plans/rows/X54/diag/separation-seeds.txt').read().split()[-12:]):
    n0 = len(log)
    try:
        P.fit_drawn(P.draw("equal40", 4, s)); print(s, "no raise")
    except RuntimeError:
        print(s, log[n0:])
