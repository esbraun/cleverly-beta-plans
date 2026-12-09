import warnings, sys, time, numpy as np, pandas as pd
from cleverly.longitudinal import StructuralNestedMean
from cleverly.learners import GLM
warnings.simplefilter("ignore")
ex = lambda x: 1 / (1 + np.exp(-x))
c = float(sys.argv[1]); R = int(sys.argv[2]); n = int(sys.argv[3])
def law(seed):
    rng = np.random.default_rng(seed)
    W = rng.normal(size=n); A1 = rng.binomial(1, ex(W))
    L2 = W + A1 + rng.normal(size=n)
    A2 = rng.binomial(1, ex(0.5 * L2 + c * (1 - A1)))   # weak cell is A1 = 0 (complement)
    Y = W + L2 + A1 + (0.5 + 0.7 * A1) * A2 + rng.normal(size=n)
    return pd.DataFrame(dict(W=W, A1=A1, L2=L2, A2=A2, Y=Y))
kw = dict(outcome="Y", treatment=["A1", "A2"], baseline=["W"], time_varying=[[], ["L2"]], family="gaussian")
out = []; t0=time.time()
for s in range(R):
    d = law(900 + s)
    k_int = int(min((d.A2 == 0).sum(), (d.A2 == 1).sum()))
    on = d.A1 == 1
    k_a1 = int(min((d.A2[on] == 0).sum(), (d.A2[on] == 1).sum()))
    k_cell0 = int(min((d.A2[~on] == 0).sum(), (d.A2[~on] == 1).sum()))
    try:
        r = StructuralNestedMean({"a": 1, "n": 0}, reference="n", blip_features={1: [], 2: ["A1"]},
            outcome_learner=GLM(), treatment_learner=GLM(family="binomial"), n_folds=5, random_state=s).fit(d, **kw)
        fr = r.to_frame().set_index("estimand").loc["blip[A2:1:intercept]"]
        out.append((s, k_int, k_a1, k_cell0, fr.psi - 0.5, fr.std_err, float(fr.ci_lower <= 0.5 <= fr.ci_upper), ""))
    except Exception as e:
        out.append((s, k_int, k_a1, k_cell0, np.nan, np.nan, np.nan, type(e).__name__+":"+str(e)[:60]))
df = pd.DataFrame(out, columns=["seed","k_int","k_a1","k_cell0","err","se","cov","exc"])
df.to_csv(f"/tmp/x165-f10-review/comp_c{c}.csv", index=False)
print("time", round(time.time()-t0,1))
print(df[["k_int","k_a1","k_cell0"]].describe().round(1))
df["band"]=pd.cut(df.k_cell0,[-1,0,2,5,10,1000])
print(df.groupby("band",observed=True).agg(reps=("seed","size"),fit=("cov","count"),cov=("cov","mean"),sd=("err","std"),se=("se","mean")).round(2))
print(df.exc[df.exc!=""].value_counts().head())
