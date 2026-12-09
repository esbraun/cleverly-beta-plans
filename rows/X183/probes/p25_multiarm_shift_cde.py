"""Group A: make_multi_arm (both families, default reference, conditional att/atc), make_shift_dose
(default + custom policies, closed forms), make_cde at intermediate_value 0/1. Independent route:
closed forms / 1D quad where available and plain MC at N=4e6 otherwise; plus law checks."""
import sys, numpy as np
from scipy import stats, integrate
sys.path.insert(0, "/home/user/cleverly-beta-plans/rows/X183/probes")
from p20_structs import expit, specs
import cleverly.datasets.synthetic as syn
rng = np.random.default_rng(31)
def rep(tag, lib, ref, se=None):
    gap = lib - ref
    z = "" if not se else f" z={gap/se:+.2f}"
    flag = " <-- CANDIDATE" if abs(gap) > 1e-3 and (se is None or abs(gap / se) > 4) else ""
    print(f"  {tag}: lib={lib:.7f} ref={ref:.7f} gap={gap:+.1e}{(' se=%.1e' % se) if se else ''}{z}{flag}")

# ---------------- multi-arm
labels = ["low", "medium", "high"]
def probs(w, conf=0.8):
    L = np.column_stack([np.zeros(len(w)), conf * w[:, 0] - 0.4 * w[:, 1], -0.5 * w[:, 0] + conf * w[:, 1]])
    E = np.exp(L - L.max(1, keepdims=True)); return E / E.sum(1, keepdims=True)
for fam in ("gaussian", "binomial"):
    step = [0.0, 1.0, 2.4] if fam == "gaussian" else [0.0, 0.5, 1.6]
    if fam == "gaussian":
        qa = lambda w, k: 0.6 * step[k] + w[:, 0] - 0.5 * w[:, 1] + 0.2 * w[:, 2]
    else:
        qa = lambda w, k: expit(0.6 * step[k] + 0.6 * w[:, 0] - 0.3 * w[:, 1] + 0.2 * w[:, 2] - 0.5)
    df, tr = syn.make_multi_arm(400_000, seed=5, family=fam)
    trc = syn.multi_arm_dgp(family=fam).truth(conditional=True)
    print(f"[multi_arm {fam}] keys={sorted(tr)}  conditional extra={sorted(set(trc)-set(tr))}")
    # law check
    w, = [df[["W1", "W2", "W3"]].to_numpy()]
    P = probs(w)
    for k, lab in enumerate(labels):
        obs = (df["A"] == lab).to_numpy()
        se = np.sqrt(P[:, k].mean() * (1 - P[:, k].mean()) / len(w))
        print(f"  law P(A={lab}) gen={obs.mean():.4f} model={P[:, k].mean():.4f} z={(obs.mean()-P[:, k].mean())/se:+.2f}"
              f"  E[Y|A={lab}] gen={df['Y'][obs].mean():.4f} model={qa(w[obs], k).mean():.4f}")
    # truth: exact (gaussian) / 1D quad (binomial) for means; MC for conditional
    if fam == "gaussian":
        ey = {lab: 0.6 * step[k] for k, lab in enumerate(labels)}
    else:
        sd = np.sqrt(0.36 + 0.09 + 0.04)
        ey = {lab: integrate.quad(lambda x: stats.norm.pdf(x) * expit(0.6 * step[k] - 0.5 + sd * x), -12, 12, epsabs=1e-13)[0]
              for k, lab in enumerate(labels)}
    for lab in labels:
        rep(f"ey[{lab}]", tr[f"ey[{lab}]"], ey[lab])
    base = "high"
    for lab in ("low", "medium"):
        rep(f"ate[{lab} vs {base}]", tr[f"ate[{lab} vs {base}]"], ey[lab] - ey[base])
    # conditional by MC with simulated arms
    N = 4_000_000; w = rng.normal(size=(N, 3)); P = probs(w)
    u = rng.random(N); arm = (u[:, None] > np.cumsum(P, 1)).sum(1)
    for lab in ("low", "medium"):
        k = labels.index(lab); t = qa(w, k) - qa(w, 2)
        for stem, c in (("att", k), ("atc", 2)):
            sel = arm == c; v = t[sel]
            rep(f"{stem}[{lab} vs high]", trc[f"{stem}[{lab} vs high]"], v.mean(), v.std() / np.sqrt(sel.sum()))
    # reference override
    tr_low = syn.multi_arm_dgp(family=fam).truth(reference="low")
    rep("ate[high vs low] (reference='low')", tr_low["ate[high vs low]"], ey["high"] - ey["low"])

# ---------------- shift dose
print("[shift_dose]")
df, tr = syn.make_shift_dose(400_000, seed=8)
W = df[["W1", "W2", "W3"]].to_numpy(); A = df["A"].to_numpy(); Y = df["Y"].to_numpy()
mu = 2 + 0.7 * W[:, 0] - 0.3 * W[:, 1]; r = A - mu
Qm = lambda w, a: 1 + 0.5 * a + 0.25 * a**2 + w[:, 0] - 0.5 * w[:, 1] + 0.2 * w[:, 2]
print(f"  law: mean(A-mu)={r.mean():+.4f} sd(A-mu)={r.std():.4f} (want 0,1); mean(Y-Q)={np.mean(Y-Qm(W,A)):+.4f} sd={np.std(Y-Qm(W,A)):.4f} (want 0,0.8)")
v = 0.49 + 0.09 + 1.0; s = np.sqrt(v)   # A ~ N(2, 1.58) marginally
EA, EA2 = 2.0, v + 4.0
nat = 1 + 0.5 * EA + 0.25 * EA2
def unc(d):  # uncapped: E[Q(A+d)] - E[Q(A)] = 0.5 d + 0.25 (2 d EA + d^2)
    return 0.5 * d + 0.25 * (2 * d * EA + d * d)
def capped(d, cap):  # increment only where A + d <= cap
    c = cap - d; zc = (c - 2) / s
    P = stats.norm.cdf(zc); EA_tr = 2 * P - s * stats.norm.pdf(zc)   # E[A 1(A<=c)]
    return (0.5 * d + 0.25 * d * d) * P + 0.25 * 2 * d * EA_tr
rep("ey_policy[natural course]", tr["ey_policy[natural course]"], nat)
rep("ey_policy[+0.5]", tr["ey_policy[+0.5]"], nat + capped(0.5, 5.0))
rep("ate_policy[+0.5 vs natural course]", tr["ate_policy[+0.5 vs natural course]"], capped(0.5, 5.0))
pol = ((0.0, None, "nc"), (1.0, None, "+1"), (0.5, 3.0, "+0.5cap3"), (-0.7, None, "-0.7"))
_, tr2 = syn.make_shift_dose(50, seed=1, policies=pol)
rep("ate_policy[+1 vs nc]", tr2["ate_policy[+1 vs nc]"], unc(1.0))
rep("ate_policy[-0.7 vs nc]", tr2["ate_policy[-0.7 vs nc]"], unc(-0.7))
rep("ate_policy[+0.5cap3 vs nc]", tr2["ate_policy[+0.5cap3 vs nc]"], capped(0.5, 3.0))
# empirical policy check on generator's own data (plug-in with true Q at shifted dose)
d = np.where(A + 0.5 > 5.0, A, A + 0.5)
rep("ate_policy[+0.5] via own data E_n[Q(d(A))-Y]", tr["ate_policy[+0.5 vs natural course]"],
    np.mean(Qm(W, d) - Y), np.std(Qm(W, d) - Y) / np.sqrt(len(Y)))

# ---------------- cde at z = 0 / 1 (closed forms)
print("[cde]")
for zv, (e1, e0) in ((0.0, (1.4, 0.5)), (1.0, (3.4, 1.9))):
    _, tr = syn.make_cde(100, seed=1, intermediate_value=zv)
    for k, ref in (("ey1", e1), ("ey0", e0), ("ate", e1 - e0), ("att", e1 - e0), ("atc", e1 - e0)):
        rep(f"z={zv:g} {k}", tr[k], ref)
    # sample keys at z=1 recomputed
    if zv == 1.0:
        df, tr = syn.make_cde(2000, seed=4, intermediate_value=1.0)
        sp = specs()["cde"]; w = df[["W1", "W2", "W3"]].to_numpy()
        print("  z=1 sample_ate recomputed gap:", abs(tr["sample_ate"] - (sp.q(w, 1, 1) - sp.q(w, 0, 1)).mean()))
