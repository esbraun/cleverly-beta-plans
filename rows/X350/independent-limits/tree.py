"""The prototype against main on random laws. final_library.py <main|proto> <hazard|iterated_mean> <seed> <fits> <out.jsonl>
Run once with each library on PYTHONPATH, then compare.py reads both files. Each fit: 2 or 3 causes, 1 to 3 visits,
static or dynamic plan, weights (some 0) or not, n 100/300/600. Half of the laws have a last hazard of 1 for the followers."""
import json, sys
import cleverly
from common import *
which, model, seed, R, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
import os, pathlib
root=pathlib.Path(os.environ["PYTHONPATH"].split(";")[0])
assert pathlib.Path(cleverly.__file__).is_relative_to(root)
print("tree",os.environ["TREE"],out,seed,R,model,pathlib.Path(cleverly.__file__).relative_to(pathlib.Path.cwd()),{k:os.environ[k] for k in ("OPENBLAS_NUM_THREADS","OMP_NUM_THREADS","MKL_NUM_THREADS","PYTHONHASHSEED","RNG")},flush=True)
if os.environ["RNG"]!="off": np.random.seed(int(os.environ["RNG"]))

def draw(g):
    n = int(g.choice([100, 300, 600])); K = int(g.integers(1, 4)); J = int(g.integers(2, 4)); static = bool(g.integers(2)); wt = bool(g.integers(2))
    w = np.repeat([0, 1], n // 2); a = g.integers(0, 2, n); f = (a == 1) if static else (a == w)
    hi = list(g.uniform(.1, .5, K)); lo = g.uniform(.1, .4, K); hi[-1] = 1.0 if g.integers(2) else 1 - g.uniform(.5, 6) * 2 / n
    share = g.dirichlet(np.full(J, 2.0)); kind = g.choice(J, n, p=share); alive = np.ones(n, bool); d = {"W": w, "A": a}
    for k in range(K):
        e = alive & (g.random(n) < np.where(f, hi[k], lo[k])); alive = alive & ~e
        for j in range(J): d[f"{'PQR'[j]}{k+1}"] = (~alive & (kind == j)).astype(int)
        d[f"E{k+1}"] = (~alive).astype(int)
    d = pd.DataFrame(d); d["wt"] = np.where(g.random(n) < .1, 0.0, g.uniform(.5, 2, n)) if wt else 1.0
    if wt and g.integers(2): d.loc[f & (d[f"E{K}"] == 0), "wt"] = 0.0   # the only survivors weigh nothing
    return d, K, "PQR"[:J], static, wt, f
def status(call):
    try: e = call()
    except Exception as x: return ["error", type(x).__name__, str(x)[:80]]
    return [e.psi, e.plugin_std_error, e.inference, e.support.label]
fh = open(out, "w")
def same(x, y):
    """Bit for bit: every field of the two estimates but the record and, for a function, its status and label."""
    import dataclasses, pickle
    f = lambda e: {k: v for k, v in vars(e).items() if k not in ("all_failed", "inference", "support", "reference_df", "small_sample_df", "acceleration", "bootstrap", "design_status")}
    a, b = f(x), f(y); return a.keys() == b.keys() and all(pickle.dumps(a[k]) == pickle.dumps(b[k]) for k in a)
SEEN = []
if which == "proto":
    import dataclasses, cleverly.longitudinal.estimator as E
    real = E._with_all_failed
    def watched(data, estimates, contributors):
        after = real(data, estimates, contributors)
        SEEN.append(list(estimates) == list(after) and all(same(estimates[k], after[k]) and (estimates[k].inference, estimates[k].support, estimates[k].reference_df) == (after[k].inference, after[k].support, after[k].reference_df) for k in estimates))
        return after
    E._with_all_failed = watched
import cleverly.longitudinal.hazard as hz
from threadpoolctl import threadpool_info
print([(p["internal_api"],p["num_threads"],p.get("architecture")) for p in threadpool_info()],flush=True)
orig=hz.solve_per_horizon
def watched_solve(start,inputs,t,*args,**kwargs):
    state,h=orig(start,inputs,t,*args,**kwargs)
    if tag=="causes":
        np.savez(out+"_"+str(i)+"_"+str(t),start=start.logits,g=inputs.q,initial=h.score_initial,trace=h.trace,end=state.logits)
        print(i,t,h.n_iter,h.failure,h.trace[0],h.trace[-1],flush=True)
    return state,h
hz.solve_per_horizon=watched_solve

for i in range(R):
    g = np.random.default_rng([seed, i]); d, K, cs, static, wt, f = draw(g)
    reg = {"one": 1, "ctl": 0} if static else REG; lab = "one" if static else "rule"
    keep = f & (d.wt > 0); last = keep & ((d[f"E{K-1}"] == 0) if K > 1 else True)
    full = bool(last.any() and (d.loc[last, f"E{K}"] == 1).all())
    ends = [c for c in cs if (d.loc[keep, f"{c}{K}"] == 1).any()]
    base = dict(reference="ctl", horizons=list(range(1, K + 1)), n_folds=1, treatment_learner=LogisticRegression(), outcome_learner=T2().set_params(random_state=int(os.environ["TREE"])))
    base.update(dict(survival_model="hazard") if model == "hazard" else dict(pseudo_learner=LinearRegression()))
    if len(sys.argv) > 6: base["tol"] = float(sys.argv[6])   # a deliberate change of the fit, for control.py
    row = dict(i=i, n=len(d), K=K, declared=cs, static=static, wt=wt, full=full, seen=ends)
    for tag, outcome in (("causes", {c: [f"{c}{k+1}" for k in range(K)] for c in cs}), ("any", [f"E{k+1}" for k in range(K)])):
        try: r = LTMLE(reg, **base).fit(d, outcome=outcome, treatment="A", baseline=["W"], weights="wt")
        except Exception as x: row[tag] = [type(x).__name__, str(x)[:100]]; continue
        q = {k: status(lambda: e) for k, e in r.estimates.items()}; row[tag + ' converged'] = bool(r.converged)
        if tag == "causes":
            N = [f"cif_regimen[{lab}, {c} @ t={K}]" for c in cs]; D = [f"ate_regimen[{lab} vs ctl, {c} @ t={K}]" for c in cs]
            q["T"] = status(lambda: r.contrast(lambda x: float(x.sum()), N, scale="level")); q["dT"] = status(lambda: r.contrast(lambda x: float(x.sum()), D))
            q["S"] = status(lambda: r.contrast(lambda x: 1 - float(x.sum()), N, scale="level")); q["1-2"] = status(lambda: r.contrast(lambda x: x[0] - x[1], N[:2]))
            q["seen"] = status(lambda: r.contrast(lambda x: float(x.sum()), [f"cif_regimen[{lab}, {c} @ t={K}]" for c in ends], scale="level")) if len(ends) > 1 else None
            q["logT"] = status(lambda: r.contrast(lambda x: float(np.log(x.sum())), N))
            if K > 1: q["last visit"] = status(lambda: r.contrast(lambda x: float(x[:len(cs)].sum() - x[len(cs):].sum()), N + [f"cif_regimen[{lab}, {c} @ t={K-1}]" for c in cs]))
            t = r.incidence_total(); t = t[(t.regimen == lab) & (t.time == K)].iloc[0]; q["table"] = [float(t.total), float(t.get("std_err", np.nan)), t.get("inference", None)]
        else:
            q["T"] = q[f"risk_regimen[{lab} @ t={K}]"]; q["dT"] = q[f"ate_regimen[{lab} vs ctl @ t={K}]"]
        q["rmst"] = status(lambda: r.rmst(lab, K + 1)); q["drmst"] = status(lambda: r.rmst(lab, K + 1, versus="ctl"))
        row[tag] = q
        if which == "proto" and tag == "causes":
            off = dataclasses.replace(r, estimates={k: dataclasses.replace(e, all_failed=()) for k, e in r.estimates.items()}) if any(e.all_failed for e in r.estimates.values()) else r
            H = [k for k in r.estimates if "ate" not in k and k.startswith("cif")]
            fs = [lambda x: float(x.sum()), lambda x: float(np.log(x[0] + x[1])), lambda x: float(x[0] - x[-1]), lambda x: float((x ** 2).sum())]
            row["exact"] = bool(SEEN and all(SEEN) and all(same(r.contrast(h, H), off.contrast(h, H)) for h in fs) and same(r.rmst(lab, K + 1), off.rmst(lab, K + 1)))
            SEEN.clear()
    fh.write(json.dumps(row) + "\n"); fh.flush()


