"""p43: make_point_survival / point_survival_truth, all documented options.

Independent routes:
  (a) own simulator of the intervened process (Bernoulli/exponential draws, coefficients re-typed
      from the module), N = 2e6 per arm, compared with every truth key;
  (b) law check: own simulator of the observed process vs the generator (event-code-by-time
      shares, wide column means);
  (c) on the generator's own long data (no L): cell-stratified Aalen-Johansen standardised over
      the known W law, which is consistent because dropout depends only on (A, W) there.
"""
import os, sys
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np
from cleverly.datasets import make_point_survival, point_survival_truth

def expit(x): return 1/(1+np.exp(-x))
DOSES = np.arange(6.0)

def arm_eff(a, arms, dose):
    if dose: return -0.12*a
    if arms == 3: return np.where(a == 1, -0.45, np.where(a == 2, -0.2, 0.0))
    return -0.45*a
def treated(a, dose): return a/5 if dose else np.minimum(a, 1)
def haz(k, a, w1, w2, l, arms, dose, scale):
    h = expit(-2.3 + 0.08*(k-1) + arm_eff(a, arms, dose) + 0.35*w1 + 0.15*w2 + 0.5*l)
    return h*scale.get(k, 1.0) if scale else h
def cause1(a, w1, dose): return expit(0.1 + 0.8*treated(a, dose) - 0.3*w1)
def drop(a, w1, w2, l, dose): return 0.03 + 0.02*treated(a, dose) + 0.02*w1 + 0.01*w2 + 0.02*l
def cov(w1, a, prev, dose): return expit(-0.5 + 0.6*w1 - 0.5*treated(a, dose) + 0.8*prev)
def rate(a, w1, w2, arms, dose): return np.exp(-1.6 + arm_eff(a, arms, dose) + 0.35*w1 + 0.15*w2)
def endm(a, w1, w2, arms, dose): return expit(-0.4 - 1.3*arm_eff(a, arms, dose) - 0.3*w1 + 0.2*w2)
def gprob(w1, w2, arms, dose):
    if dose:
        c = 2 + 0.5*w1 + 0.25*w2
        wt = np.exp(-(DOSES[None]-c[:, None])**2/(2*1.5**2)); return wt/wt.sum(1, keepdims=True)
    if arms == 3:
        p1 = 0.25 + 0.1*w1; p2 = 0.25 + 0.04*w2; return np.column_stack([1-p1-p2, p1, p2])
    q = 0.3 + 0.15*w1 + 0.075*w2; return np.column_stack([1-q, q])

def draw_w(N, rng, weight=None):
    if weight is None:
        return rng.binomial(1, 0.5, N).astype(float), rng.integers(0, 4, N).astype(float)
    cells = [(a, b) for a in (0, 1) for b in range(4)]
    pr = np.array([weight(a, b) for a, b in cells]); pr = pr/pr.sum()
    idx = rng.choice(8, N, p=pr); c = np.array(cells, float)[idx]; return c[:, 0], c[:, 1]

def sim_cf(level_or_policy, N, rng, arms=2, causes=1, K=5, tv=False, dose=None, scale=None,
           cont=False, grid=None, eos=False, weight=None):
    w1, w2 = draw_w(N, rng, weight)
    if callable(level_or_policy):
        pr = level_or_policy(w1, w2); u = rng.random(N)
        lv = DOSES if dose else np.arange(float(arms))
        a = lv[np.minimum((u[:, None] > np.cumsum(pr, 1)).sum(1), pr.shape[1]-1)]
    else:
        a = np.full(N, float(level_or_policy))
    if eos:
        y = rng.random(N) < endm(a, w1, w2, arms, dose); return np.array([[y.mean()]])
    if cont:
        T = rng.exponential(1/rate(a, w1, w2, arms, dose))
        return np.array([[(T <= g).mean()] for g in grid])
    alive = np.ones(N, bool); prev = np.zeros(N); cum = np.zeros((K, causes)); ev = np.zeros(N, int)
    for k in range(1, K+1):
        if tv and k > 1: prev = (rng.random(N) < cov(w1, a, prev, dose)).astype(float)
        l = prev if tv else 0.0
        fired = alive & (rng.random(N) < haz(k, a, w1, w2, l, arms, dose, scale))
        c1 = rng.random(N) < cause1(a, w1, dose)
        ev[fired] = np.where(c1[fired], 1, 2) if causes == 2 else 1
        alive &= ~fired
        for j in range(causes): cum[k-1, j] = (ev == j+1).mean()
    return cum

out = []
def p(*a):
    s = " ".join(str(x) for x in a); print(s); out.append(s); sys.stdout.flush()
WORST = [0.0]
def compare(name, truth_arr, mc_arr, N, keys=None):
    truth_arr = np.asarray(truth_arr, float).reshape(np.shape(mc_arr))
    se = np.sqrt(np.clip(mc_arr*(1-mc_arr), 1e-12, None)/N)
    zz = (truth_arr - mc_arr)/se
    m = np.max(np.abs(zz)); WORST[0] = max(WORST[0], m)
    i = np.unravel_index(np.argmax(np.abs(zz)), zz.shape)
    p(f"  {name}: max|gap|/se={m:.2f} (at {i}: truth={truth_arr[i]:.6f} mc={mc_arr[i]:.6f}) max|gap|={np.max(np.abs(truth_arr-mc_arr)):.1e}")

N = 2_000_000
rng = np.random.default_rng(2024)

def check_cfg(label, **kw):
    """truth dict keys vs own MC, and identities."""
    arms = kw.get("arms", 2); causes = kw.get("causes", 1); K = kw.get("n_times", 5)
    cont = kw.get("continuous_event_time", False); eos = kw.get("end_of_study", False)
    f, truth = make_point_survival(n=1000, seed=0, **kw)
    p(f"== {label}: {len(truth)} keys; cols={list(f.columns)} ==")
    grid = kw.get("grid") or ((0.5, 1.0, 2.0, 3.0)[:K] if (cont and K <= 4) else (tuple(k/2 for k in range(1, K+1)) if cont else None))
    curves = {}
    for lev in range(arms):
        mc = sim_cf(lev, N, rng, arms=arms, causes=causes, K=K, tv=kw.get("time_varying", False),
                    scale=kw.get("hazard_scale"), cont=cont, grid=grid, eos=eos)
        curves[lev] = mc
        if eos:
            t = np.array([[truth[f"ey_regimen[arm{lev}]"]]])
        elif causes == 1:
            t = np.array([[truth[f"risk_regimen[arm{lev} @ t={k}]"]] for k in range(1, K+1)])
        else:
            t = np.array([[truth[f"cif_regimen[arm{lev}, {c} @ t={k}]"] for c in ("relapse", "death")] for k in range(1, K+1)])
        compare(f"arm{lev}", t, mc, N)
    # identities: contrasts
    err = 0.0
    for lev in range(1, arms):
        for k in range(1, K+1):
            if eos:
                err = max(err, abs(truth[f"ate_regimen[arm{lev} vs arm0]"] - (truth[f"ey_regimen[arm{lev}]"] - truth["ey_regimen[arm0]"]))); break
            if causes == 1:
                err = max(err, abs(truth[f"ate_regimen[arm{lev} vs arm0 @ t={k}]"] - (truth[f"risk_regimen[arm{lev} @ t={k}]"] - truth[f"risk_regimen[arm0 @ t={k}]"])))
            else:
                for c in ("relapse", "death"):
                    err = max(err, abs(truth[f"ate_regimen[arm{lev} vs arm0, {c} @ t={k}]"] - (truth[f"cif_regimen[arm{lev}, {c} @ t={k}]"] - truth[f"cif_regimen[arm0, {c} @ t={k}]"])))
    p(f"  contrast identity max err={err:.1e}")
    if causes == 2:
        f1, t1 = make_point_survival(n=1000, seed=0, **{**kw, "causes": 1})
        e = max(abs(truth[f"cif_regimen[arm{l}, relapse @ t={k}]"] + truth[f"cif_regimen[arm{l}, death @ t={k}]"] - t1[f"risk_regimen[arm{l} @ t={k}]"]) for l in range(arms) for k in range(1, K+1))
        p(f"  sum over causes == one-cause risk: max err={e:.1e}")
    if not eos:
        mono = all(np.all(np.diff([truth[k] for k in sorted(truth) if k.startswith(("risk_regimen[arm%d @" % l, "cif_regimen[arm%d, relapse" % l))]) >= -1e-15) for l in range(arms))
    return f, truth

check_cfg("default (2 arms, 1 cause, K=5)")
check_cfg("3 arms, 2 causes, K=4", arms=3, causes=2, n_times=4)
check_cfg("wide, time_varying, 2 causes, K=5", layout="wide", time_varying=True, causes=2)
check_cfg("wide, time_varying, 3 arms, hazard_scale {3:0.3, 5:0.6}", layout="wide", time_varying=True, arms=3, hazard_scale={3: 0.3, 5: 0.6})
check_cfg("long, hazard_scale {2:0.5}, 2 causes", causes=2, hazard_scale={2: 0.5})
check_cfg("K=8", n_times=8)
check_cfg("continuous K=4 default grid", continuous_event_time=True, n_times=4)
check_cfg("continuous K=5 default grid", continuous_event_time=True)
check_cfg("continuous custom grid", continuous_event_time=True, n_times=3, grid=(0.7, 1.4, 2.9))
check_cfg("continuous 3 arms", continuous_event_time=True, arms=3, n_times=4)
check_cfg("end_of_study 2 arms", layout="wide", end_of_study=True, n_times=3)
check_cfg("end_of_study 3 arms", layout="wide", end_of_study=True, arms=3)

p("== dose: point_survival_truth (truth dict is empty on a dose draw) ==")
_, td = make_point_survival(n=500, seed=0, dose="discrete")
p(f"  truth dict empty: {td == {}}")
for lev in (0, 3, 5):
    t = point_survival_truth(lambda a, b, lev=lev: [1.0 if i == lev else 0.0 for i in range(6)], dose="discrete")
    compare(f"dose static {lev}", t, sim_cf(lev, N, rng, dose="discrete"), N)
    t = point_survival_truth(lambda a, b, lev=lev: [1.0 if i == lev else 0.0 for i in range(6)], dose="discrete", causes=2, time_varying=True)
    compare(f"dose static {lev}, 2 causes, tv", t, sim_cf(lev, N, rng, dose="discrete", causes=2, tv=True), N)
pol = lambda a, b: gprob(np.atleast_1d(float(a)), np.atleast_1d(float(b)), 2, "discrete")[0]
t = point_survival_truth(pol, dose="discrete")
compare("dose natural-course policy", t, sim_cf(lambda w1, w2: gprob(w1, w2, 2, "discrete"), N, rng, dose="discrete"), N)
shift = lambda a, b: np.eye(6)[min(int(round(2 + 0.5*a + 0.25*b)) + 1, 5)]
t = point_survival_truth(shift, dose="discrete", continuous_event_time=True, n_times=4)
compare("dose rule, continuous", t, sim_cf(lambda w1, w2: np.eye(6)[np.minimum(np.round(2+0.5*w1+0.25*w2).astype(int)+1, 5)], N, rng, dose="discrete", cont=True, grid=(0.5, 1, 2, 3)), N)
t = point_survival_truth(lambda a, b: [0.2]+[0.0]*4+[0.8], dose="discrete", end_of_study=True)
compare("dose stochastic, end_of_study", t, sim_cf(lambda w1, w2: np.tile([0.2, 0, 0, 0, 0, 0.8], (len(w1), 1)), N, rng, dose="discrete", eos=True), N)

p("== weight tilt ==")
wt = lambda a, b: 1.0 + b + 2.0*a
t = point_survival_truth(lambda a, b: [0.0, 1.0], weight=wt, causes=2)
compare("weight 1+w2+2w1, arm1, 2 causes", t, sim_cf(1, N, rng, causes=2, weight=wt), N)
t = point_survival_truth(lambda a, b: [1.0, 0.0, 0.0], arms=3, weight=wt, end_of_study=True)
compare("weight, 3 arms eos arm0", t, sim_cf(0, N, rng, arms=3, eos=True, weight=wt), N)

p("== law check (observed data, n=1e6) ==")
def sim_obs_long(n, rng, arms=2, causes=1, K=5, cont=False, grid=None):
    w1, w2 = draw_w(n, rng); pr = gprob(w1, w2, arms, None)
    a = np.minimum((rng.random(n)[:, None] > np.cumsum(pr, 1)).sum(1), arms-1).astype(float)
    g = grid or tuple(float(k) for k in range(1, K+1))
    if cont:
        T = rng.exponential(1/rate(a, w1, w2, arms, None)); time = np.minimum(T, g[-1]); ev = (T <= g[-1]).astype(int)
        gone = np.zeros(n, bool)
        for v in g[:-1]:
            lv = ~gone & (T > v) & (rng.random(n) < drop(a, w1, w2, 0, None))
            time = np.where(lv, v, time); ev = np.where(lv, 0, ev); gone |= lv
        return w1, w2, a, time, ev
    alive = np.ones(n, bool); time = np.full(n, g[-1]); ev = np.zeros(n, int)
    for k in range(1, K+1):
        dr = alive & (rng.random(n) < drop(a, w1, w2, 0, None)) if k > 1 else np.zeros(n, bool)
        time[dr] = g[k-2]; alive &= ~dr
        fi = alive & (rng.random(n) < haz(k, a, w1, w2, 0, arms, None, None))
        c1 = rng.random(n) < cause1(a, w1, None)
        time[fi] = g[k-1]; ev[fi] = np.where(c1[fi], 1, 2) if causes == 2 else 1; alive &= ~fi
    return w1, w2, a, time, ev

def law_long(label, **kw):
    n = 1_000_000
    f, _ = make_point_survival(n=n, seed=77, **kw)
    s = sim_obs_long(n, np.random.default_rng(78), arms=kw.get("arms", 2), causes=kw.get("causes", 1),
                     K=kw.get("n_times", 5), cont=kw.get("continuous_event_time", False), grid=kw.get("grid"))
    G = (f["W1"].to_numpy(float), f["W2"].to_numpy(float), f["A"].to_numpy(float), f["time"].to_numpy(float), f["event"].to_numpy(int))
    zs = []
    for i, nm in enumerate(("W1", "W2", "A")):
        zs.append((nm, (G[i].mean()-s[i].mean())/np.sqrt(G[i].var()/n + s[i].var()/n)))
    if kw.get("continuous_event_time"):
        for q in (0.25, 0.75, 1.5, 2.5):
            x, y = (G[3] <= q) & (G[4] == 1), (s[3] <= q) & (s[4] == 1)
            zs.append((f"P(T<={q},ev1)", (x.mean()-y.mean())/np.sqrt(x.var()/n+y.var()/n)))
        x, y = G[4] == 0, s[4] == 0; zs.append(("P(cens)", (x.mean()-y.mean())/np.sqrt(x.var()/n+y.var()/n)))
    else:
        for tv in np.unique(np.concatenate([G[3], s[3]])):
            for e in np.unique(s[4]):
                x, y = (G[3] == tv) & (G[4] == e), (s[3] == tv) & (s[4] == e)
                zs.append((f"P(t={tv:g},e={e})", (x.mean()-y.mean())/np.sqrt(x.var()/n+y.var()/n+1e-30)))
    m = max(zs, key=lambda z: abs(z[1]))
    p(f"  law {label}: {len(zs)} cells, max |z|={abs(m[1]):.2f} at {m[0]}")
    return G

G = law_long("default long")
law_long("3 arms 2 causes K=4", arms=3, causes=2, n_times=4)
law_long("discrete grid (0.2,0.9,1.7,4)", n_times=4, grid=(0.2, 0.9, 1.7, 4.0))
law_long("continuous K=4 (own sim on default grid 0.5,1,2,3)", continuous_event_time=True, n_times=4, grid=(0.5, 1.0, 2.0, 3.0))
law_long("continuous K=3 custom grid", continuous_event_time=True, n_times=3, grid=(0.7, 1.4, 2.9))

def law_wide(label, sim_kw, **kw):
    n = 1_000_000
    f, _ = make_point_survival(n=n, seed=88, layout="wide", **kw)
    # own observed wide simulator
    r = np.random.default_rng(89); arms = kw.get("arms", 2); causes = kw.get("causes", 1); K = kw.get("n_times", 5)
    tv = kw.get("time_varying", False); scale = kw.get("hazard_scale"); eos = kw.get("end_of_study", False)
    w1, w2 = draw_w(n, r); pr = gprob(w1, w2, arms, None)
    a = np.minimum((r.random(n)[:, None] > np.cumsum(pr, 1)).sum(1), arms-1).astype(float)
    cols = {}; ins = np.ones(n, bool); prev = np.zeros(n)
    if eos:
        for k in range(1, K+1):
            st = r.random(n) >= drop(a, w1, w2, 0, None); cols[f"C{k}"] = np.where(ins, st, np.nan); ins &= st
        cols["Y"] = np.where(ins, r.random(n) < endm(a, w1, w2, arms, None), np.nan)
    else:
        for k in range(1, K+1):
            if tv and k > 1:
                prev = (r.random(n) < cov(w1, a, prev, None)).astype(float); cols[f"L{k}"] = np.where(ins, prev, np.nan)
            l = prev if tv else 0.0
            dr = (r.random(n) < drop(a, w1, w2, l, None)) if k > 1 else np.zeros(n, bool)
            cols[f"C{k}"] = np.where(ins, ~dr, np.nan); st = ins & ~dr
            fi = r.random(n) < haz(k, a, w1, w2, l, arms, None, scale); c1 = r.random(n) < cause1(a, w1, None)
            if causes == 2:
                cols[f"R{k}"] = np.where(st, fi & c1, np.nan); cols[f"D{k}"] = np.where(st, fi & ~c1, np.nan)
            else:
                cols[f"Y{k}"] = np.where(st, fi, np.nan)
            ins = st & ~fi
    zs = []
    for c, v in cols.items():
        x = f[c].to_numpy(float); x = x[~np.isnan(x)]; y = v[~np.isnan(v)].astype(float)
        zs.append((c, (x.mean()-y.mean())/np.sqrt(x.var()/x.size + y.var()/y.size + 1e-30)))
    m = max(zs, key=lambda z: abs(z[1]))
    p(f"  law wide {label}: {len(zs)} columns, max |z|={abs(m[1]):.2f} at {m[0]}; C1 all ones: {bool(np.all(f['C1'].to_numpy(float) == 1)) if not eos else 'n/a (eos)'}")

law_wide("tv 2 causes", {}, time_varying=True, causes=2)
law_wide("tv 3 arms hazard_scale", {}, time_varying=True, arms=3, hazard_scale={3: 0.3, 5: 0.6})
law_wide("end_of_study", {}, end_of_study=True, n_times=3)

p("== cluster_size: per-row law and truth unchanged ==")
fc, tc = make_point_survival(n=1_000_000, seed=5, cluster_size=40)
_, t0 = make_point_survival(n=1000, seed=5)
p(f"  truth identical: {tc == t0}; cols={list(fc.columns)}")
for c in ("W1", "W2", "A"):
    x = fc[c].to_numpy(float); ids = fc["id"].to_numpy(int); cl = np.bincount(ids, x - x.mean())
    se = np.sqrt((cl**2).sum())/x.size
    ref = {"W1": 0.5, "W2": 1.5, "A": 0.3 + 0.15*0.5 + 0.075*1.5}[c]
    p(f"  mean {c}={x.mean():.4f} expected {ref:.4f} cluster-z={(x.mean()-ref)/se:+.2f}; constant W within cluster: {bool(np.all(np.diff(fc.groupby('id')[c].nunique().to_numpy()) == 0)) if c != 'A' else '-'}")

p("== route (c): cell-stratified Aalen-Johansen on generator long data, standardised ==")
def aj_route(kw, n=2_000_000, seed=303):
    f, truth = make_point_survival(n=n, seed=seed, **kw)
    w1, w2, a, tm, ev = (f[c].to_numpy(float) for c in ("W1", "W2", "A", "time", "event"))
    arms = kw.get("arms", 2); causes = kw.get("causes", 1); K = kw.get("n_times", 5)
    g = tuple(float(k) for k in range(1, K+1))
    for lev in range(arms):
        cum = np.zeros((K, causes))
        for x1 in (0, 1):
            for x2 in range(4):
                m = (w1 == x1) & (w2 == x2) & (a == lev); S = 1.0; run = np.zeros(causes)
                for k in range(K):
                    risk = m & (tm >= g[k]); d = [(m & (tm == g[k]) & (ev == j+1)).sum() for j in range(causes)]
                    nr = risk.sum(); hj = np.array(d)/nr
                    run = run + S*hj; S *= 1 - hj.sum(); cum[k] += 0.125*run
        if causes == 1:
            t = np.array([[truth[f"risk_regimen[arm{lev} @ t={k}]"]] for k in range(1, K+1)])
        else:
            t = np.array([[truth[f"cif_regimen[arm{lev}, {c} @ t={k}]"] for c in ("relapse", "death")] for k in range(1, K+1)])
        na = (a == lev).sum(); se = np.sqrt(np.clip(t*(1-t), 1e-9, None)/na)*1.3
        p(f"  AJ arm{lev} {kw}: max|AJ - truth|={np.max(np.abs(cum-t)):.1e} max|gap|/approx-se={np.max(np.abs(cum-t)/se):.2f} (approx se = 1.3*sqrt(F(1-F)/n_arm))")
aj_route({})
aj_route({"arms": 3, "causes": 2, "n_times": 4})

p("== doc example ==")
p("  risk_regimen[arm1 @ t=3] (doc 0.2596):", round(make_point_survival(n=200, seed=0, n_times=3)[1]["risk_regimen[arm1 @ t=3]"], 4))
p("== edge: grid length vs n_times ==")
for kw in ({"continuous_event_time": True, "grid": (0.5, 1.0, 2.0)}, {"grid": (1.0, 2.0, 3.0)}, {"grid": (1.0, 2.0, 3.0, 4.0, 5.0, 6.0)}):
    try:
        f, t = make_point_survival(n=200, seed=0, **kw); p(f"  {kw}: ok, {len(t)} keys, max time={f['time'].max()}")
    except Exception as e:
        p(f"  {kw}: {type(e).__name__}: {e}")
p(f"WORST |gap|/se over MC truth comparisons: {WORST[0]:.2f}")
open(os.path.join(os.path.dirname(__file__), "out", "p43_point_survival.txt"), "w").write("\n".join(out) + "\n")
