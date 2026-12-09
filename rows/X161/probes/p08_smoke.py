"""C2 Monte Carlo smoke (200 reps, n=2000): FE and stacked plug-in learned-rule value against the
data-adaptive truth computed independently (each fold's outcome model refitted by hand, evaluated on
a 200k truth draw); OptimalRuleValue with known g against Psi_d0; contrast vs Static(1)."""
import warnings, sys, json; warnings.simplefilter("ignore")
from multiprocessing import Pool
from base import *
from cleverly import OptimalRuleValue, LearnedRuleContrast
from cleverly.interventions import Static
from sklearn.linear_model import LogisticRegression
NT = 200_000
rt = np.random.default_rng(12345); TW1, TW2 = rt.normal(size=NT), rt.normal(size=NT)
def Q(a, W1, W2): return expit(-0.2 + 0.5*W2 + 1.0*(a == 1)*(W1 - 0.3))
PSI_OPT = np.maximum(Q(1, TW1, TW2), Q(0, TW1, TW2)).mean(); EY1 = Q(1, TW1, TW2).mean()
def draw(n, seed):
    r = np.random.default_rng(seed); W1, W2 = r.normal(size=n), r.normal(size=n)
    g1 = expit(0.4*W1 - 0.3*W2); A = r.binomial(1, g1).astype(float); Y = r.binomial(1, Q(A, W1, W2)).astype(float)
    return pd.DataFrame(dict(W1=W1, W2=W2, A=A, Y=Y, g1=g1, g0=1 - g1))
def fold_truth(df, r):
    fid = np.asarray(r.nuisance.folds.assignment); V = fid.max() + 1
    X = df[["A", "W1", "W2"]].to_numpy(); vals, masses = [], []
    for v in range(V):
        tr = fid != v; m = oq().fit(X[tr], df.Y.to_numpy()[tr])
        T1 = np.column_stack([np.ones(NT), TW1, TW2]); T0 = T1.copy(); T0[:, 0] = 0
        d = (m.predict_proba(T1)[:, 1] - m.predict_proba(T0)[:, 1]) > 0
        vals.append(np.where(d, Q(1, TW1, TW2), Q(0, TW1, TW2)).mean()); masses.append((~tr).sum())
    vals, masses = np.array(vals), np.array(masses)
    return vals.mean(), (vals*masses).sum()/masses.sum()
def one(seed):
    df = draw(2000, seed); out = {}
    m = lambda fe: TMLEMethod(models=ModelSpec(outcome_learner=oq(), treatment_learner=LogisticRegression(C=1e6, max_iter=2000)), cross_fitting=CrossFitting(n_folds=10, fold_evaluation=fe), runtime=Runtime(random_state=seed))
    for fe in (True, False):
        r = sstudy(df).estimate(LearnedRuleValue(), method=m(fe)); e = r[list(r.keys())[0]]
        t_fe, t_st = fold_truth(df, r)
        out["fe" if fe else "st"] = (e.psi, e.std_error, *e.ci, t_fe if fe else t_st)
    r = sstudy(df, treatment_probabilities={0.0: "g0", 1.0: "g1"}).estimate(OptimalRuleValue(), method=m(True)); e = r[list(r.keys())[0]]
    out["opt"] = (e.psi, e.std_error, *e.ci, PSI_OPT, e.support.label)
    r = sstudy(df).estimate(LearnedRuleContrast(against=(Static(1),)), method=m(True)); e = r["ate_learned_rule[learned rule vs always 1]"]
    out["con"] = (e.psi, e.std_error, *e.ci, t_fe := fold_truth(df, r)[0] - EY1)
    return out
if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    with Pool(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as p: res = p.map(one, range(1000, 1000 + R))
    json.dump(res, open("out/p08_smoke.json", "w"), default=str)
    for k in ("fe", "st", "opt", "con"):
        a = np.array([r[k][:5] for r in res], float); psi, se, lo, hi, t = a.T
        err = psi - t; cov = np.mean((lo <= t) & (t <= hi))
        print(f"{k}: reps {len(a)} coverage {cov:.3f} (MC SE {np.sqrt(cov*(1-cov)/len(a)):.3f}) bias {err.mean():+.4f} (MC SE {err.std()/np.sqrt(len(a)):.4f}) SE/SD {se.mean()/err.std():.3f}" + (f" label {res[0][k][5]}" if k == "opt" else ""))
