"""X137 acceptance runs (plan-remaining.md, section 4): baseline against candidate, alternating, one BLAS thread, one process at a time.

    acc.py drive BASE CAND OUT CELL...    three rounds of (base, cand) timed in fresh processes, one fit warm in each, then the two peaks
    acc.py report OUT                     the table and the agreement of the estimates

CELL is kind-size: gcomp-100000x100, ipw-..., gform-20000x20, glmb-1000x10 (binomial), glmg-... (Gaussian), panel-100000x100,
walk-T12n8000l0, walk-T12n4000l1, walk-T3n8000l1. A cell followed by "!" runs the candidate only, once, with its peak.
Peak is the resident high-water mark above the fit's entry (VmHWM after clear_refs).
"""
import json, os, subprocess, sys, time, warnings
from pathlib import Path
HERE = Path(__file__).resolve(); AUDIT = HERE.parents[3] / "external-review/library-audit-2026-12-06"


def status(name):
    return next(int(l.split()[1]) * 1024 for l in open("/proc/self/status") if l.startswith(name))


def work(cell):
    """(callable that fits once and returns (seconds, numbers)), the bytes of one history design."""
    import numpy as np, pandas as pd, cleverly
    kind, size = cell.split("-"); r = np.random.default_rng(0)
    def timed(f):
        def g():
            t = time.perf_counter(); out = f(); return time.perf_counter() - t, out
        return g
    if kind == "walk":
        T, rest = size[1:].split("n"); n, later = map(int, rest.split("l")); T = int(T)
        from cleverly.longitudinal import LTMLE, hazard as _h; import importlib
        hz, hb = importlib.import_module("cleverly.longitudinal.hazard"), importlib.import_module("cleverly.longitudinal.hazard_backward")
        from sklearn.linear_model import LinearRegression, LogisticRegression
        W = r.normal(size=(n, 3)); f = {f"W{j}": W[:, j] for j in range(3)}; A = r.binomial(1, 1 / (1 + np.exp(-.4 * W[:, 0]))); f["A"] = A
        alive, L, tv, Y, ev = np.ones(n, bool), W[:, 1].copy(), [], [], np.zeros(n)
        for t in range(1, T + 1):
            if later and t > 1: L = .6 * L + .3 * A + r.normal(size=n) * .7; f[f"L{t}"] = np.where(alive, L, np.nan)
            e = alive & (r.random(n) < 1 / (1 + np.exp(2.6 - .4 * L + .4 * A))); ev = np.maximum(ev, e); f[f"Y{t}"] = ev.copy(); alive &= ~e; Y.append(f"Y{t}"); tv.append([f"L{t}"] if later and t > 1 else [])
        df, spent, walk = pd.DataFrame(f), [0.0], hz.walk_curve
        def w(*a, **k):
            t0 = time.perf_counter(); o = walk(*a, **k); spent[0] += time.perf_counter() - t0; return o
        hz.walk_curve = hb.walk_curve = w
        def once():
            spent[0] = 0.0
            est = LTMLE({"always": 1, "never": 0}, outcome_learner=LogisticRegression(), **({"pseudo_learner": LinearRegression()} if later else {}), treatment_learner=LogisticRegression(), n_folds=2, random_state=0, survival_model="hazard", targeting="one_step", simultaneous=False)
            res = est.fit(df, outcome=Y, treatment="A", baseline=["W0", "W1", "W2"], time_varying=tv if later else None)
            return spent[0], res.to_frame().select_dtypes("number").to_numpy().ravel().tolist()
        return once, 8 * n * 5
    n, p = map(int, size.split("x"))
    if kind.startswith("glm"):
        from cleverly.learners import GLM
        x = r.normal(size=(n, p)); y = (r.random(n) < 1 / (1 + np.exp(-x[:, 0]))).astype(float) if kind == "glmb" else x[:, 0] + r.normal(size=n)
        family = "binomial" if kind == "glmb" else "gaussian"; reps = max(1, 200000 // n)
        def f():
            for _ in range(reps): m = GLM(family=family).fit(x, y)
            return m.coef_.tolist()
        g = timed(f)
        return (lambda: (lambda o: (o[0] / reps, o[1]))(g())), 8 * n * (p + 1)
    if kind == "panel":
        import hashlib
        from cleverly.longitudinal import LongitudinalData
        T = 5; f = {"id": np.repeat(np.arange(n), T), "t": np.tile(np.arange(T), n)}
        for j in range(p - 5): f[f"W{j}"] = np.repeat(r.normal(size=n), T)
        for j in range(5): f[f"L{j}"] = r.normal(size=n * T)
        f["A"] = r.binomial(1, .5, n * T); f["Y"] = np.repeat(r.normal(size=n), T); df = pd.DataFrame(f)
        def f():
            return LongitudinalData.from_long_panel(df, unit="id", time="t", treatment="A", baseline=[f"W{j}" for j in range(p - 5)], time_varying=[f"L{j}" for j in range(5)], outcome="Y")
        def once():
            s, d = timed(f)(); h = hashlib.sha256()
            for v in vars(d).values():
                for a in (v if isinstance(v, tuple) else (v,)):
                    if isinstance(a, np.ndarray) and a.dtype.kind != "O": h.update(a.tobytes())
            return s, [int(h.hexdigest()[:12], 16)]
        return once, 8 * n * p
    sys.path.insert(0, str(AUDIT))
    from harness.data import make
    frame, truth = make("longitudinal", n=n, p=p, seed=0, n_truth=1000, categorical="codes"); d = dict(truth.design)
    study = cleverly.CausalStudy(frame, design=cleverly.LongitudinalTreatment(**d)); est = cleverly.RegimeContrast({"always": 1, "never": 0}, reference="never")
    m, kw = kind, {}
    if kind == "gform": m = cleverly.ParametricGFormulaMethod(covariate_types={c: "normal" for b in d["time_varying"] for c in b}, n_draws=10)
    if os.environ.get("BUDGET"): kw["max_memory_bytes"] = int(float(os.environ["BUDGET"]))
    H = pd.get_dummies(frame[list(d["baseline"])], drop_first=True).shape[1] + sum(len(b) for b in d["time_varying"]) + len(d["treatment"])
    def fit():
        res = study.estimate(est, method=m, random_state=0, **kw); ic = res.influence_curves
        return res.to_frame().select_dtypes("number").to_numpy().ravel().tolist() + [float(np.std(ic[k])) for k in sorted(ic)] + [float(ic[k][i]) for k in sorted(ic) for i in range(0, n, max(1, n // 50))]
    return timed(fit), 8 * n * H


def big(cell):
    """A cell whose fit takes minutes: each timed process fits once and gives its peak too."""
    return cell.startswith(("gcomp-100000", "ipw-100000", "gcomp-300000", "ipw-300000", "walk-T12"))


def child(cell, mode, out):
    warnings.simplefilter("ignore"); once, design = work(cell)
    if mode == "peak" or big(cell):
        open("/proc/self/clear_refs", "w").write("5"); entry = status("VmRSS"); wall, numbers = once(); row = {"peak": status("VmHWM") - entry, "entry": entry, "wall": wall, "walls": [wall]}
    else:
        walls = [once() for _ in range(2)]; numbers = walls[-1][1]; row = {"walls": [w for w, _ in walls]}
    Path(out).write_text(json.dumps({"cell": cell, "design": design, "numbers": numbers, "load": os.getloadavg()[0], **row}))


def drive(base, cand, out, cells):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    def run(tree, name, cell, mode, k):
        target = out / f"{cell}--{name}--{mode}{k}.json"
        if target.exists(): return
        env = dict(os.environ, PYTHONPATH=f"{tree}/src", **{v: "1" for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS")})
        p = subprocess.run([sys.executable, str(HERE), "child", cell, mode, str(target)], env=env, cwd="/tmp", capture_output=True, text=True)
        r = json.loads(target.read_text()) if p.returncode == 0 else {}
        print("ok" if r else "FAILED", cell, name, mode, k, {x: r[x] for x in ("walls", "peak", "wall", "load") if x in r} or p.stderr[-600:], flush=True)
    for cell in cells:
        if cell.endswith("!"): run(cand, "cand", cell[:-1], "peak", 0); continue
        for k in range(3):
            for tree, name in ((base, "base"), (cand, "cand"))[:: 1 if k % 2 == 0 else -1]: run(tree, name, cell, "time", k)
        for tree, name in ((base, "base"), (cand, "cand")):
            if not big(cell): run(tree, name, cell, "peak", 0)
    print("DONE", flush=True)


def report(out):
    import numpy as np
    rows = {}
    for f in sorted(Path(out).glob("*.json")):
        cell, name, mode = f.stem.split("--"); rows.setdefault(cell, {}).setdefault(name, {})[mode] = json.loads(f.read_text())
    print("| cell | wall base s | wall new s | ratio | peak base MB | peak new MB | ratio | designs new | worst relative difference |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for cell, v in rows.items():
        def best(s): return float(np.median([r["walls"][-1] for m, r in v.get(s, {}).items() if m.startswith("time")] or [np.nan]))
        def peak(s): return max([r["peak"] for r in v.get(s, {}).values() if "peak" in r] or [np.nan])
        a, b = (next(iter(v.get(s, {"": {"numbers": []}}).values()))["numbers"] for s in ("base", "cand"))
        gap = np.nan
        if a and len(a) == len(b):
            x, y = np.array(a, float), np.array(b, float); k = np.isfinite(x) & np.isfinite(y); gap = float(np.max(np.abs(x - y)[k] / np.maximum(np.maximum(np.abs(x), np.abs(y))[k], 1e-300))) if (np.isnan(x) == np.isnan(y)).all() else np.inf
        d = next(iter(next(iter(v.values())).values()))["design"]
        print(f"| {cell} | {best('base'):.4g} | {best('cand'):.4g} | {best('cand') / best('base'):.2f} | {peak('base') / 1e6:.0f} | {peak('cand') / 1e6:.0f} | {peak('cand') / peak('base'):.2f} | {peak('cand') / d:.2f} | {gap:.1e} |")


if __name__ == "__main__":
    mode, *a = sys.argv[1:]
    child(*a) if mode == "child" else drive(*a[:3], a[3:]) if mode == "drive" else report(a[0])
