"""p45: make_heart_failure / heart_failure_truth (truth is a DataFrame).

Independent routes:
  (a) structural MC of the separable world (death hazard at a_D, then readmission among
      those who did not die at a_Y), N = 2e6 per dose pair, vs every row of the truth frame
      (first="death");
  (b) law check of the generator vs own observed simulator;
  (c) plug-in from the generator's own data (n = 2e6): nonparametric cell-by-dose discrete
      hazards of death and of readmission-among-not-dead, then both order functionals
      (death first, readmission first) assembled from those estimates and compared with
      heart_failure_truth(first="death"/"readmission").
"""
import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
import pandas as pd
from cleverly.datasets import make_heart_failure, heart_failure_truth

def expit(x): return 1/(1+np.exp(-x))
POT = np.array([0.0, 0.6, 1.2]); FL = np.array([0.0, -0.3, -0.6])
def lamD(k, d, o, pr): return expit(-3.8 + 0.1*(k-1) + 0.8*o + 0.3*pr + POT[np.asarray(d, int)])
def hY(k, d, o, pr): return expit(-2.2 - 0.1*(k-1) + 0.2*o + 0.35*pr + FL[np.asarray(d, int)])
def leave(d, o, pr): return expit(-3.0 + 0.3*o + 0.15*pr + 0.2*d)
def dprob(o, pr):
    s = np.column_stack([np.zeros_like(o, dtype=float), 0.3 + 0.35*pr - 0.4*o, -0.7 + 0.7*pr - 0.9*o])
    w = np.exp(s); return w/w.sum(1, keepdims=True)

out = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s)

f, truth = make_heart_failure(n=10, seed=0)
p("== truth frame shape/columns ==")
p(f"  shape={truth.shape} columns={list(truth.columns)}")
p(f"  pairs={sorted(set(zip(truth.readmission_dose, truth.death_dose)))}")

p("== (a) structural MC of the separable world, every row ==")
N = 2_000_000; rng = np.random.default_rng(45); worst = 0.0
for ay in range(3):
    for ad in range(3):
        o = rng.binomial(1, 0.4, N); pr = rng.integers(0, 4, N)
        alive = np.ones(N, bool); ev = np.zeros(N, int); res = []
        for k in (1, 2, 3):
            died = alive & (rng.random(N) < lamD(k, ad, o, pr))
            readm = alive & ~died & (rng.random(N) < hY(k, ay, o, pr))
            ev[died] = 2; ev[readm] = 1; alive &= ~(died | readm)
            res.append(((ev == 1).mean(), (ev == 2).mean()))
        rows = truth[(truth.readmission_dose == ay) & (truth.death_dose == ad)].sort_values("day")
        for i, (r_mc, d_mc) in enumerate(res):
            for col, m in (("readmission", r_mc), ("death", d_mc)):
                t = float(rows[col].iloc[i]); se = np.sqrt(m*(1-m)/N); z = (t-m)/se
                worst = max(worst, abs(z))
                if abs(z) > 3: p(f"  ay={ay} ad={ad} day={rows.day.iloc[i]} {col}: truth={t:.5f} mc={m:.5f} z={z:+.2f}")
        p(f"  ay={ay} ad={ad}: day90 readm truth={rows.readmission.iloc[2]:.5f} mc={res[2][0]:.5f}; death truth={rows.death.iloc[2]:.5f} mc={res[2][1]:.5f}")
p(f"  worst |gap|/se over 54 cells: {worst:.2f}")
p("  truth frame == heart_failure_truth per pair:",
  all(np.allclose(truth[(truth.readmission_dose == a) & (truth.death_dose == b)][["day", "readmission", "death"]].to_numpy(),
                  heart_failure_truth(a, b)[["day", "readmission", "death"]].to_numpy(), atol=0, rtol=0) for a in range(3) for b in range(3)))
p("  first='readmission' equals first='death' at equal doses:",
  max(float(np.max(np.abs(heart_failure_truth(a, a, first='readmission')[["readmission", "death"]].to_numpy() - heart_failure_truth(a, a)[["readmission", "death"]].to_numpy()))) for a in range(3)))

p("== (b) law check, n = 1e6 ==")
n = 1_000_000
fg, _ = make_heart_failure(n=n, seed=7)
G = {c: fg[c].to_numpy(float) for c in fg.columns}
r = np.random.default_rng(8)
o = r.binomial(1, 0.4, n); pr = r.integers(0, 4, n)
dose = np.minimum((r.random(n)[:, None] > np.cumsum(dprob(o, pr), 1)).sum(1), 2)
day = np.full(n, 90.0); ev = np.zeros(n, int); fol = np.ones(n, bool); st = 0
for k, end in enumerate((30, 60, 90), 1):
    if k > 1:
        lv = fol & (r.random(n) < leave(dose, o, pr)); day[lv] = st; fol &= ~lv
    di = fol & (r.random(n) < lamD(k, dose, o, pr)); re = fol & ~di & (r.random(n) < hY(k, dose, o, pr))
    fi = di | re; day[fi] = r.integers(st+1, end+1, n)[fi]; ev[re] = 1; ev[di] = 2; fol &= ~fi; st = end
S = {"older": o.astype(float), "prior_admissions": pr.astype(float), "dose": dose.astype(float), "day": day, "event": ev.astype(float)}
for c in S:
    p(f"  mean {c}: z={(G[c].mean()-S[c].mean())/np.sqrt(G[c].var()/n+S[c].var()/n):+.2f}")
zs = []
for e in (0, 1, 2):
    for lo, hi in ((0, 30), (30, 60), (60, 90)):
        for dd in (0, 1, 2):
            u = ((G["event"] == e) & (G["day"] > lo) & (G["day"] <= hi))[G["dose"] == dd]
            v = ((S["event"] == e) & (S["day"] > lo) & (S["day"] <= hi))[S["dose"] == dd]
            zs.append(((u.mean()-v.mean())/np.sqrt(u.var()/u.size+v.var()/v.size+1e-30), e, lo, dd))
m = max(zs, key=lambda z: abs(z[0])); p(f"  27 event-by-month-by-dose cells: max |z|={abs(m[0]):.2f} at {m[1:]}")
for e in (1, 2):
    dd = G["day"][G["event"] == e]; p(f"  event {e}: day range [{dd.min():g},{dd.max():g}], integers: {bool(np.all(dd == np.round(dd)))}")
dd = G["day"][G["event"] == 0]; p(f"  event 0 days: {sorted(set(dd.tolist()))}")

p("== (c) plug-in of both order functionals from generator data (n = 2e6) ==")
n = 2_000_000
fg, _ = make_heart_failure(n=n, seed=17)
o, pr, dose, day, ev = (fg[c].to_numpy(float) for c in ("older", "prior_admissions", "dose", "day", "event"))
month = np.ceil(day/30.0)
# at risk entering month k: no event before and not left before month k
#   left after check k-1 -> day == 30(k-1) with event 0 (and not at day 90)
def haz_est(k, d, oo, pp):
    m = (dose == d) & (o == oo) & (pr == pp)
    risk = m & (day > 30*(k-1)) & ~((ev == 0) & (day == 30*(k-1)))
    risk = m & ((day > 30*(k-1)) | ((day == 30*(k-1)) & (ev > 0) & False))
    risk = m & ((ev > 0) & (month >= k) | (ev == 0) & (day >= 30*k))
    nr = risk.sum(); nd = (risk & (ev == 2) & (month == k)).sum(); ny = (risk & (ev == 1) & (month == k)).sum()
    return nd/nr, ny/nr  # observed lambda_D and observed readmission subdistribution hazard (= h_Y (1 - lambda_D))
H = {(k, d, oo, pp): haz_est(k, d, oo, pp) for k in (1, 2, 3) for d in range(3) for oo in (0, 1) for pp in range(4)}
def functional(ay, ad, first):
    tot = np.zeros((3, 2))
    for oo in (0, 1):
        for pp in range(4):
            mass = (0.4 if oo else 0.6)/4; S_ = 1.0; run = np.zeros(2)
            for k in (1, 2, 3):
                lDd, lYd = H[(k, ad, oo, pp)]; lDy, lYy = H[(k, ay, oo, pp)]
                if first == "death":
                    ld = lDd; ly = (lYy/(1-lDy))*(1-ld)
                else:
                    ly = lYy; ld = lDd/(1-lYd)*(1-ly)
                run = run + S_*np.array([ly, ld]); S_ *= 1-ly-ld; tot[k-1] += mass*run
    return tot
worst_c = 0.0
for first in ("death", "readmission"):
    for ay in range(3):
        for ad in range(3):
            est = functional(ay, ad, first); t = heart_failure_truth(ay, ad, first=first)[["readmission", "death"]].to_numpy()
            gap = np.max(np.abs(est-t)); worst_c = max(worst_c, gap)
            se = np.sqrt(np.clip(t*(1-t), 1e-9, None)/(n/3))*1.5
            p(f"  first={first:11s} ay={ay} ad={ad}: max|plug-in - truth|={gap:.1e}  max|gap|/approx-se={np.max(np.abs(est-t)/se):.2f}")
p(f"  worst plug-in gap {worst_c:.1e}")
p("  separable vs order functionals differ at unequal doses (readmission-first, ay=2 ad=0, day 90):",
  heart_failure_truth(2, 0, first="readmission").iloc[2].to_dict(), heart_failure_truth(2, 0).iloc[2].to_dict())
p("== doc examples ==")
p("  heart_failure_truth(2,0) readmission (doc [0.0998, 0.1752, 0.2327]):", heart_failure_truth(2, 0)["readmission"].round(4).tolist())
_, tr = make_heart_failure(n=200, seed=0)
p("  high/high day90 death (doc 0.361):", round(float(tr.query("readmission_dose == 2 and death_dose == 2 and day == 90")["death"].iloc[0]), 4))
p("  truth independent of n/seed:", make_heart_failure(n=50, seed=3)[1].equals(tr))
open(os.path.join(os.path.dirname(__file__), "out", "p45_heart_failure.txt"), "w").write("\n".join(out) + "\n")
