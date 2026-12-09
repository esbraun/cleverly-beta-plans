"""Group A: make_biased_sample (population keys, ate_selected, which rows sample_* use, selection law),
DGP.incremental_truth by simulating the tilted assignment, and numeric claims in docstrings."""
import sys, numpy as np
from scipy import stats, integrate
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X183/probes")
from p20_structs import expit, specs
import cleverly.datasets.synthetic as syn
S = specs()
x, wts = np.polynomial.hermite_e.hermegauss(200); wts /= wts.sum()

print("[biased_sample]")
sp = S["biased_population"]
v = 0.16 + 0.09; gs = expit(np.sqrt(v) * x)
Eg, Egg = (wts * gs).sum(), (wts * gs * (1 - gs)).sum()
att = 1 + 1.2 * 0.4 * Egg / Eg; atc = 1 - 1.2 * 0.4 * Egg / (1 - Eg)
pi = lambda w1: np.clip(expit(0.9 * w1 - 0.2), 0.15, 0.9)
Epi = integrate.quad(lambda t: stats.norm.pdf(t) * pi(t), -12, 12, epsabs=1e-13, points=[-1.7, 2.6])[0]
Ewpi = integrate.quad(lambda t: stats.norm.pdf(t) * t * pi(t), -12, 12, epsabs=1e-13, points=[-1.7, 2.6])[0]
ate_sel_pop = 1 + 1.2 * Ewpi / Epi
df, tr = syn.make_biased_sample(4000, seed=3)
for k, ref in (("ey1", 2.0), ("ey0", 1.0), ("ate", 1.0), ("att", att), ("atc", atc)):
    print(f"  {k}: lib={tr[k]:.7f} exact={ref:.7f} gap={tr[k]-ref:+.1e}")
print("  keys:", sorted(tr))
# which rows do sample_* describe?  replay population latents (dgp.sample draws latent first from the shared rng)
popW = np.random.default_rng(3).normal(size=(4000, 2))
selW = df[["W1", "W2"]].to_numpy()
assert np.allclose(popW[np.isin(popW[:, 0], selW[:, 0])], selW)
def s_ate(w): return (sp.q(w, 1, None) - sp.q(w, 0, None)).mean()
def s_att(w):
    g = sp.g(w); t = sp.q(w, 1, None) - sp.q(w, 0, None); return (g * t).sum() / g.sum()
print(f"  sample_ate={tr['sample_ate']:.6f}  recomputed on population draw={s_ate(popW):.6f}  on returned frame={s_ate(selW):.6f}")
print(f"  sample_att={tr['sample_att']:.6f}  recomputed on population draw={s_att(popW):.6f}  on returned frame={s_att(selW):.6f}")
print(f"  ate_selected={tr['ate_selected']:.6f}  in-sample on returned frame={s_ate(selW):.6f}  population E[tau|S=1]={ate_sel_pop:.6f}")
print(f"  n_selected={tr['n_selected']:.0f} rows={len(df)} n_population={tr['n_population']:.0f}")
print(f"  sampling_prob == clip(expit(0.9 W1 - 0.2),.15,.9): {np.allclose(df.sampling_prob, pi(df.W1))}; weight==1/prob: {np.allclose(df.sampling_weight, 1/df.sampling_prob)}")
sels, fr = [], []
for seed in range(40):
    d2, t2 = syn.make_biased_sample(4000, seed=seed); sels.append(t2["ate_selected"]); fr.append(len(d2) / 4000)
sels = np.array(sels)
print(f"  ate_selected over 40 seeds (n_pop=4000): mean={sels.mean():.4f} sd={sels.std(ddof=1):.4f} vs population {ate_sel_pop:.4f}; z(mean)={(sels.mean()-ate_sel_pop)/(sels.std(ddof=1)/np.sqrt(40)):+.2f}")
print(f"  selected fraction mean={np.mean(fr):.4f} vs E[pi]={Epi:.4f}")
d3, t3 = syn.make_biased_sample(400_000, seed=1)
print(f"  large draw: ate_selected={t3['ate_selected']:.5f}; unweighted mean W1 in sample={d3.W1.mean():.4f} vs E[W1 pi]/E[pi]={Ewpi/Epi:.4f}")
# law: outcome model among selected
Ws = d3[["W1", "W2"]].to_numpy(); A = d3.A.to_numpy(); Y = d3.Y.to_numpy()
m = np.where(A == 1, sp.q(Ws, 1, None), sp.q(Ws, 0, None)); r = Y - m
g = sp.g(Ws)
print(f"  law among selected: mean(Y-Q)={r.mean():+.4f} (se {r.std()/np.sqrt(len(r)):.4f}); mean(A-g)={np.mean(A-g):+.4f} (se {np.sqrt(np.mean(g*(1-g))/len(g)):.4f})")
# Horvitz-Thompson second route for the population ATE on the selected sample
wgt = d3.sampling_weight.to_numpy()
ht = np.sum(wgt * (A * Y / g - (1 - A) * Y / (1 - g))) / np.sum(wgt)
print(f"  HT/IPW (sampling x treatment weights) ATE on selected large draw = {ht:.4f} vs truth 1.0")

print("[incremental_truth]  MC of the tilted assignment A* ~ Bern(dg/(dg+1-g)), N=4e6")
rng = np.random.default_rng(77)
for name, dgp, key in (("linear", syn.linear_dgp(), "linear_ate"), ("binary", syn.binary_outcome_dgp(), "binary_outcome"),
                       ("nonlinear", syn.nonlinear_dgp(), "nonlinear_ate"), ("weak_overlap", syn.weak_overlap_dgp(), "weak_overlap_s3")):
    deltas = [1.0, 2.0, 0.5]
    lib = dgp.incremental_truth(deltas)
    sp2 = S[key]; w = rng.normal(size=(4_000_000, sp2.nlat)); g = sp2.g(w)
    vals = {}
    for dl in deltas:
        p = dl * g / (dl * g + 1 - g); a = rng.random(len(g)) < p
        y = np.where(a, sp2.q(w, 1, None), sp2.q(w, 0, None)); vals[dl] = (y.mean(), y.std() / np.sqrt(len(y)))
    ks = sorted(lib)
    for k in ks:
        if k.startswith("ey_ipsi"):
            dl = [d for d in deltas if k.endswith(f"[{syn.__dict__.get('_', '')}") or True]
    eys = [k for k in ks if k.startswith("ey_ipsi")]
    print(f"  {name}: keys={ks}")
    # map key -> delta via order of insertion
    for (k, val), dl in zip([(k, lib[k]) for k in lib if k.startswith("ey_ipsi")], deltas):
        m, se = vals[dl]; print(f"    {k} (delta={dl}): lib={val:.6f} mc={m:.6f} z={(val-m)/se:+.2f}")
    ref = list(k for k in lib if k.startswith("ey_ipsi"))[0]
    for k in lib:
        if k.startswith("ate_ipsi"):
            nm = k[len("ate_ipsi["):].split(" vs ")[0]
            print(f"    {k}: identity gap = {abs(lib[k] - (lib['ey_ipsi['+nm+']'] - lib[ref])):.1e}")

print("[docstring numeric claims]")
_, th = syn.make_heterogeneous(10, seed=0)
print(f"  heterogeneous: doc 'near 1.68, 1.00, 0.32'; truth att={th['att']:.4f} ate={th['ate']:.4f} atc={th['atc']:.4f}")
for st in (1.0, 2.0):
    g_, q_, miss = __import__("p20_structs").mo_parts(st)
    df, _ = syn.make_missing_outcome(400_000, seed=2, strength=st)
    W = df[["W1", "W2", "W3"]].to_numpy(); A = df.A.to_numpy()
    p = np.where(A == 1, miss(W, 1.0), miss(W, 0.0))
    print(f"  missing_outcome strength={st:g}: observed fraction={df.Delta.mean():.4f}; 1st pct of P(Delta=1|A,W)={np.percentile(p,1):.4f}")
w = np.random.default_rng(0).normal(size=(2_000_000, 4))
m1, m0 = S["nonlinear_bounded"].q(w, 1, None), S["nonlinear_bounded"].q(w, 0, None)
mm = np.concatenate([m1, m0]); print(f"  nonlinear_bounded: mean range on 4e6 draws [{mm.min():.4f}, {mm.max():.4f}] (doc (0.110, 0.943)); min beta shape={12*min(mm.min(),1-mm.max()):.3f} (doc > 0.68)")
mb = []
for st in (1.0, 2.0, 3.0):
    sp3 = S["missing_outcome_bounded_s2"] if st == 2.0 else S["missing_outcome_bounded_s1"]
w3 = np.random.default_rng(1).normal(size=(2_000_000, 3)); sp3 = S["missing_outcome_bounded_s2"]
mm = np.concatenate([sp3.q(w3, 1, None), sp3.q(w3, 0, None)])
print(f"  missing_outcome_bounded s2: mean range [{mm.min():.4f}, {mm.max():.4f}] (doc (0.06, 0.94)); min shape={12*min(mm.min(),1-mm.max()):.3f} (doc > 0.72)")
def icc(y, cl):
    k = np.bincount(cl); ok = k == k.max(); kk = k.max()
    keep = ok[cl]; y, cl = y[keep], cl[keep]
    _, cl = np.unique(cl, return_inverse=True); G = cl.max() + 1
    mu = np.bincount(cl, y) / kk; msb = kk * np.sum((mu - y.mean())**2) / (G - 1)
    msw = np.sum((y - mu[cl])**2) / (len(y) - G); return (msb - msw) / (msb + (kk - 1) * msw)
for fam, doc in (("binomial", 0.319), ("gaussian", 0.645)):
    df, _ = syn.make_clustered(200_000, seed=11, family=fam)
    print(f"  clustered {fam}: outcome ICC (one-way ANOVA) = {icc(df.Y.to_numpy(), df.cluster.to_numpy().astype(int)):.3f} (doc {doc})")
