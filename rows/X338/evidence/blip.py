"""BlipProjection coefficients when the cumulative bound clips. python blip.py SRC OUT BOUND A0 N REPS (law of plans.py)"""
import sys; A = sys.argv[1:]
sys.argv = ["x", A[0], A[1], "blip", A[2], A[3], A[4], A[5]]
exec(open("plans.py").read().split("def Xd")[0])
from cleverly.longitudinal import BlipProjection
def one(s):
    warnings.simplefilter("ignore"); d, _ = law(n, np.random.default_rng([338, 2, s]))
    f = BlipProjection(features={1: ["W"], 2: ["L2"]}, g_bounds=bound if bound == "auto" else (float(bound), 1.), n_folds=2, outcome_learner=GLM(), pseudo_learner=GLM(), treatment_learner=GLM(),
        simultaneous=False, random_state=1).fit(d, outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]])
    r = []
    for k, e in f.items():
        try: r.append((s, k, e.psi, e.std_error, *e.ci, e.inference, e.support.label))
        except Exception: r.append((s, k, e.psi, np.nan, np.nan, np.nan, e.inference, e.support.label))
    return r
if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: D = pd.DataFrame([q for z in ex.map(one, range(reps), chunksize=5) for q in z], columns="s k psi se lo hi st lab".split())
    D.to_csv(out, index=False); print("blip", bound, "a0", a0, "n", n)
    for k, g in D.groupby("k"):
        o = g.dropna(subset=["lo"]); m = o.psi.mean()
        print(f"   {k:40s} n={len(g)} mean={m:.4f} cover_own={((o.lo<=m)&(o.hi>=m)).mean():.3f} rmsSE/SD={np.sqrt((o.se**2).mean())/o.psi.std():.3f} {g.st.value_counts().to_dict()} {g.lab.value_counts().to_dict()}")
