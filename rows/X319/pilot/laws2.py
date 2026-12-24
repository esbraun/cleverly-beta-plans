"""The study's laws (plan section 5) on the prototype rule. usage: laws2.py SEED REPS CELL [THIN]"""
import sys, warnings, numpy as np, pandas as pd
warnings.simplefilter("ignore")
import proto2 as proto
from scipy import stats
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.estimators import TMLE
from cleverly.bases import Linear, Modifiers
from cleverly.effect_modification import EffectModification
from cleverly.longitudinal import LTMLE, BlipProjection, LongitudinalData
from cleverly.msm import MSM
J, M = 200, 10
n, G1 = J*M, .4; expit = lambda x: 1/(1+np.exp(-x))
class _T(BaseEstimator):
    """Unpenalised regression on the columns and the declared products, by design width."""
    def __init__(self, products=None, drop=()): self.products, self.drop = products, drop
    def F(self, X):
        X = np.asarray(X, float); k = X.shape[1]; e = [X[:, a]*X[:, b] for a, b in (self.products or {}).get(k, ())]
        return np.column_stack([X[:, [j for j in range(k) if j not in self.drop]]]+e)
class Reg(RegressorMixin, _T):
    def fit(self, X, y, sample_weight=None): self.m_ = LinearRegression().fit(self.F(X), y, sample_weight); return self
    def predict(self, X): return self.m_.predict(self.F(X))
class Cls(ClassifierMixin, _T):
    def fit(self, X, y, sample_weight=None): self.m_ = LogisticRegression(C=1e6, max_iter=500).fit(self.F(X), y, sample_weight); self.classes_ = self.m_.classes_; return self
    def predict_proba(self, X): return self.m_.predict_proba(self.F(X))
    def predict(self, X): return self.m_.predict(self.F(X))
class KnownG(ClassifierMixin, BaseEstimator):
    def fit(self, X, y, sample_weight=None): self.classes_ = np.array([0, 1]); return self
    def predict_proba(self, X): return np.tile([1-G1, G1], (len(X), 1))
    def predict(self, X): return np.zeros(len(X))
def thin(rng, k):  # k rows at random, or a tuple of rows per cluster
    z = np.zeros(n)
    if isinstance(k, tuple):
        g = rng.permutation(200)[:len(k)]; z[np.concatenate([10*a+rng.permutation(10)[:m] for a, m in zip(g, k)])] = 1
    elif k == 0: z = rng.integers(0, 2, n).astype(float)  # dense
    else: z[rng.permutation(n)[:k]] = 1
    return z
def point(rng, k, clustered, binary, wsd, joint6=False):
    c = np.repeat(np.arange(J), M); W, X = rng.normal(size=n), rng.uniform(-1, 1, n); V = thin(rng, k); A = rng.binomial(1, G1, n)
    if binary: Y = rng.binomial(1, expit(.4*W+A*(.3+.3*V+.6*W)-.2)).astype(float)
    else: Y = .5*W+A*(.8+.6*V+1.2*W+.3*X)+.5*V+rng.normal(size=n)+(.5*rng.normal(size=J)[c] if clustered else 0)
    d = pd.DataFrame(dict(Y=Y, A=A, W=W, X=X, V=V))
    if joint6:  # a second thin feature and a four-level factor with no effect of its own on the contrast
        d['V2'] = thin(rng, k); F = rng.integers(0, 4, n); d['Y'] += .6*A*d.V2
        for j in (1, 2, 3): d[f'F{j}'] = (F == j).astype(float)
    if clustered: d["id"] = c
    if wsd: d["w"] = np.exp(wsd*rng.normal(size=n))
    return d
def longitudinal(rng, k, clustered):
    c = np.repeat(np.arange(J), M); W = rng.normal(size=n); V, R = thin(rng, k), thin(rng, k); A1, A2 = rng.binomial(1, G1, (2, n))
    L2 = .5*W+.4*A1+rng.normal(size=n)
    Y = .5*W+.5*L2+A1*(.7+.5*V+.8*W)+A2*(.6+.5*R+.8*L2)+rng.normal(size=n)+(.5*rng.normal(size=J)[c] if clustered else 0)
    d = pd.DataFrame(dict(W=W, V=V, A1=A1, R=R, L2=L2, A2=A2, Y=Y))
    if clustered: d["id"] = c
    return d
def survival(rng, k, comp):
    W, V, A = rng.normal(size=n), thin(rng, k), rng.binomial(1, G1, n); T = 4; time = np.full(n, float(T)); ev = np.zeros(n, int); op = np.ones(n, bool)
    for t in range(1, T+1):
        for j in range(1+comp):
            f = op & (rng.random(n) < expit(-1.6+.1*t+.5*W-.4*A+.5*A*W)); time[f] = t; ev[f] = j+1; op &= ~f
    return LongitudinalData.from_time_to_event(pd.DataFrame(dict(W=W, V=V, A=A.astype(float), time=time, event=ev)), time="time", event="event", treatment="A", baseline=["W", "V"], grid=(1., 2., 3., 4.), causes={1: "one", 2: "two"} if comp else None)
P44, W8, W5 = (10, 10, 9, 8, 7), (10,)*8, (10,)*5
CELLS = {"dense_joint": ("em6", 0, 1, 0, 0, 5),   # kind, thin, clustered, binary, weight log SD, folds
 "rows_binary": ("em", 40, 0, 1, 0, 5), "rows_difference": ("em", 30, 0, 0, 0, 5), "rows_msm": ("msm", 40, 0, 0, 0, 5), "rows_ltmle": ("lmsm", 60, 0, 0, 0, 5), "rows_blip": ("blip", 40, 0, 0, 0, 5),
 "rows_hazard": ("haz", 60, 0, 0, 0, 1), "rows_competing": ("haz2", 60, 0, 0, 0, 1),
 "packed_joint": ("em6", P44, 1, 0, 0, 5), "rows_joint": ("em6", 40, 0, 0, 0, 5), "packed": ("em", P44, 1, 0, 0, 5), "packed_weighted": ("em", W8, 1, 0, .5, 5), "packed_ratio": ("lr", (10,)*6, 1, 1, 0, 5), "packed_msm": ("msm", P44, 1, 0, 0, 5), "packed_ltmle": ("lmsm", W8, 1, 0, 0, 5), "packed_blip": ("blip", P44, 1, 0, 0, 5),
 "ins_em": ("em", 40, 1, 0, 0, 1), "ins_msm": ("msm", 80, 1, 0, 0, 1), "rows_ratio": ("lr", 60, 0, 1, 0, 5)}
REG = {"n": [0, 0], "a": [1, 0], "b": [1, 1]}; DU = {"n": 0., "a": 1., "b": 2.}
def hdesign(l, h, f): a = float(l == "a1"); o = np.ones(len(f)); V = np.asarray(f["V"], float); return np.column_stack([o, a*o, h*o, V, a*V])
def fit(kind, d, cl, binary, wsd, folds):
    idk = {"id": "id"} if cl else {}; cf = folds > 1
    if kind in ("em", "em6", "lr", "msm"):
        q = {4: ((0, 1), (0, 2), (0, 3)), 8: tuple((0, j) for j in range(1, 8))}; md = ["V", "V2", "X", "F1", "F2", "F3"] if kind == "em6" else ["V", "X"] if kind == "em" and not binary else ["V"]
        est = dict(msm=MSM.linear(modifiers=["V"])) if kind == "msm" else dict(effect_modification=EffectModification(Linear(md), Modifiers(md), "difference" if kind[:2] == "em" else "log_ratio"))
        return TMLE(outcome_learner=Cls(q) if binary else Reg(q), treatment_learner=KnownG(), cross_fit=cf, random_state=1, simultaneous=False, q_bounds=None if binary or not cf else (-16., 18.), **est).fit(d, outcome="Y", treatment="A", covariates=["W", "X", "V"]+(["V2", "F1", "F2", "F3"] if kind == "em6" else []), **idk, **({"weights": "w"} if wsd else {})).single().estimates
    if kind.startswith("haz"):
        ms = MSM(design=hdesign, terms=("1", "a", "t", "V", "a:V"), link="logit", design_kind="known")
        return LTMLE({"a1": 1, "a0": 0}, n_folds=1, simultaneous=False, survival_model="hazard", targeting="one_step", msm=ms, random_state=0, outcome_learner=Cls({3: ((0, 2),)}, drop=(1,)), treatment_learner=KnownG(), censoring_learner=Cls()).fit(d).estimates
    kw = dict(outcome_learner=Reg({5: ((0, 4), (1, 4))}), pseudo_learner=Reg(), treatment_learner=KnownG(), n_folds=folds, random_state=1, simultaneous=False, q_bounds=(-20., 24.) if cf else None)
    col = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W", "V"], time_varying=[[], ["R", "L2"]], **idk)
    if kind == "blip": return BlipProjection([1, 2], features={1: ["V"], 2: ["R"]}, **kw).fit(d, **col)
    ms = MSM(design=lambda l, h, f: np.column_stack([np.ones(len(f)), np.full(len(f), DU[l]), np.asarray(f["V"]), DU[l]*np.asarray(f["V"])]), terms=("1", "dur", "V", "dur:V"), weights=lambda l, h, f: np.ones(len(f)), design_kind="known", weights_kind="known")
    return LTMLE(REG, msm=ms, **kw).fit(d, **col).estimates
def main(seed, reps, cell, k=None):
    global J, M, n
    if cell == "dense_joint": J, M = 60, 20; n = J*M
    kind, k0, cl, b, wsd, folds = CELLS[cell]; k1 = k or k0; rng = np.random.default_rng([31901, seed, sum(map(ord, cell)), int(k or 0)]); rows = []; bad = 0
    for r in range(reps):
        d = longitudinal(rng, k1, cl) if kind in ("lmsm", "blip") else survival(rng, k1, kind == "haz2") if kind.startswith("haz") else point(rng, k1, cl, b, wsd, kind == 'em6')
        try:
            E = list(fit(kind, d, cl, b, wsd, folds).items()); code = d["id"].to_numpy() if cl else None; ex = [[1., 1., .3]] if kind == "em" and not b else [[1., 1., 0, .3, 0, 0, 0]] if kind == "em6" else ()
            q = proto.blip_rule(code) if kind == "blip" else proto.rule(code, ex)
        except Exception as e:
            bad += 1
            if bad < 3: print("ERR", repr(e)[:250])
            continue
        for j, x in enumerate(q):
            if j < len(E):
                nm, e = E[j]
                try: lo, hi = e.ci
                except Exception: lo = hi = np.nan
                rows.append((r, nm, e.psi, float(e.variance)**.5, lo, hi, float(e.effective_df or np.inf), x["plain"], x["se"], x["alt"], x["d"], str(e.inference)))
            else:
                ps = np.array([e.psi for _, e in E])@np.array(ex[0]); rows.append((r, "point", ps, x["plain"], ps-1.96*x["plain"], ps+1.96*x["plain"], np.inf, x["plain"], x["se"], x["alt"], x["d"], ""))
                import joint; m = len(E); C = proto.CAP["cov"][1:m, 1:m]; dl = np.array([e.psi for _, e in E])[1:]-np.array([.6, .3] if m == 3 else [.6, .6, .3, 0, 0, 0]); T = dl@np.linalg.solve(C, dl)
                rows.append((r, "joint", T, m-1, stats.chi2.sf(T, m-1), joint.pvalue(T, proto.CAP["G"], N=2000), 0, 0, 0, 0, min(x["d"] for x in q[1:m]), ""))
    D = pd.DataFrame(rows, columns="r k psi se lo hi df plain se2 alt d st".split()); D.to_parquet(f"out2/{cell}{'_k%d' % k if k else ''}_{seed}.parquet"); return bad
if __name__ == "__main__": print(sys.argv[1:], main(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else None))
