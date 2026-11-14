import warnings, numpy as np
warnings.simplefilter("ignore")
from tests.studies import fractional_glm as fg
from tests.studies import few_cluster_crossfit_properties as P
orig = fg.QuasiBinomialGLM.fit
log = []
def fit(self, X, y, sample_weight=None):
    try:
        return orig(self, X, y, sample_weight)
    except RuntimeError:
        from scipy.special import expit
        X = np.asarray(X, float); y = np.asarray(y, float).ravel()
        w = np.ones_like(y) if sample_weight is None else np.asarray(sample_weight, float).ravel()
        d = np.column_stack([np.ones(len(X)), X]); b = np.zeros(d.shape[1])
        devs = []
        for _ in range(100):
            f = expit(d @ b); v = np.clip(f*(1-f), 1e-10, None)
            z = d @ b + (y - f)/v; r = np.sqrt(w*v)
            b = np.linalg.lstsq(d*r[:,None], z*r, rcond=None)[0]
            devs.append(fg.deviance(y, expit(d@b), w))
        m=np.average(y,weights=w); nd=fg.deviance(y,np.full_like(y,m),w); log.append((len(y), round(float(y.sum()),1), nd, devs[-1], devs[-1]/nd))
        raise
fg.QuasiBinomialGLM.fit = fit
n = 0
for r in range(200):
    try:
        P.fit_drawn(P.draw("equal40", 4, 9_204_000 + r))
    except RuntimeError:
        n += 1
        if n >= 12: break
for e in log: print(e)
