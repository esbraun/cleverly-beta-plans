"""X181 p03: diagnostic plots at the reference size (n = 100k, p = 100; balance also p = 300).

Fits once with the harness's L0 learners (cheap, adaptive route), then times each plot from the
fitted result: draw wall time, peak RSS above the pre-plot level (psutil sampler, 0.05 s), and the
time and size of savefig to PNG (dpi 100) and SVG. Run from the audit folder:
  $PY ../../rows/X181/probes/p03_scale.py <block> [n] [p]
blocks: point, point_p300, sl, long, balance_split, balance_flagged
"""
import io, json, sys, threading, time, warnings
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np, psutil
from harness import data
from harness.learners import l0
import cleverly, cleverly.plotting as P

warnings.simplefilter("ignore")
block = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 100_000
p = int(sys.argv[3]) if len(sys.argv) > 3 else 100
proc = psutil.Process()
only_balance_split = block == "long_balance_split"
if only_balance_split:
    block = "long"

def measure(tag, fn):
    plt.close("all")
    base = proc.memory_info().rss; peak = [base]; stop = [False]
    def sample():
        while not stop[0]:
            peak[0] = max(peak[0], proc.memory_info().rss); time.sleep(0.05)
    th = threading.Thread(target=sample); th.start()
    rec = {"block": block, "n": n, "p": p, "plot": tag}
    try:
        t0 = time.perf_counter(); fig = fn(); rec["draw_s"] = round(time.perf_counter() - t0, 2)
        rec["figsize_in"] = [round(x, 1) for x in fig.get_size_inches()]
        for fmt in ("png", "svg"):
            buf = io.BytesIO(); t0 = time.perf_counter(); fig.savefig(buf, format=fmt, dpi=100)
            rec[f"{fmt}_s"] = round(time.perf_counter() - t0, 2); rec[f"{fmt}_MB"] = round(buf.tell() / 1e6, 2)
    except Exception as ex:
        rec["error"] = f"{type(ex).__name__}: {str(ex)[:200]}"
    stop[0] = True; th.join()
    rec["peak_above_MB"] = round((peak[0] - base) / 1e6)
    print(json.dumps(rec), flush=True)
    plt.close("all")

def timed_fit(fn):
    t0 = time.perf_counter(); r = fn(); print(json.dumps({"block": block, "fit_s": round(time.perf_counter() - t0, 1)}), flush=True); return r

if block in ("point", "point_p300", "sl"):
    frame, truth = data.make("point", n=n, p=p, outcome="binary")
    st = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design))
    eff = st.identify(cleverly.ATE())
    if block == "sl":
        from cleverly.learners import SuperLearner
        from sklearn.linear_model import LogisticRegression
        sl = lambda: SuperLearner(library=[("l0", l0("classification")), ("lr", LogisticRegression(max_iter=200))], task="classification", n_folds=3)
        res = timed_fit(lambda: eff.estimate(outcome_learner=sl(), treatment_learner=sl(), random_state=0))
        measure("learners", lambda: P.learners(res)); measure("calibration", lambda: P.calibration(res))
    elif block == "point_p300":
        res = timed_fit(lambda: eff.estimate(outcome_learner=l0("classification"), treatment_learner=l0("classification"), random_state=0))
        measure("balance", lambda: P.balance(res)); measure("balance_page1", lambda: P.balance(res, page=1))
    else:
        res = timed_fit(lambda: eff.estimate(outcome_learner=l0("classification"), treatment_learner=l0("classification"), random_state=0, repeats=3))
        for tag, fn in [("overlap", lambda: P.overlap(res)), ("balance", lambda: P.balance(res)),
                        ("calibration", lambda: P.calibration(res)), ("influence", lambda: P.influence(res)),
                        ("influence_max2000", lambda: P.influence(res, max_points=2000)),
                        ("repeats", lambda: P.repeats(res)), ("result.plot", lambda: res.plot())]:
            measure(tag, fn)
        resb = timed_fit(lambda: eff.estimate(outcome_learner=l0("classification"), treatment_learner=l0("classification"), random_state=0, cross_fit=False, n_bootstrap=50))
        measure("bootstrap", lambda: P.bootstrap(resb))
elif block == "long":
    from cleverly.longitudinal import LTMLE
    frame, truth = data.make("longitudinal", n=n, p=p)
    d = dict(truth.design)
    res = timed_fit(lambda: LTMLE({"always": 1, "never": 0}, n_folds=2, random_state=0,
        outcome_learner=l0("regression") if frame[d["outcome"]].nunique() > 2 else l0("classification"),
        pseudo_learner=l0("regression"), treatment_learner=l0("classification"), censoring_learner=l0("classification")).fit(frame, **d))
    for tag, fn in [("overlap", lambda: P.overlap(res)), ("weights", lambda: P.weights(res)),
                    ("balance", lambda: P.balance(res)), ("calibration", lambda: P.calibration(res)),
                    ("influence", lambda: P.influence(res)), ("result.plot", lambda: res.plot())]:
        if only_balance_split and tag != "balance":
            continue
        if only_balance_split:
            from cleverly.sensitivity import covariate_balance
            holder = {}
            measure("covariate_balance_only", lambda: (holder.setdefault("t", covariate_balance(res)), plt.figure())[1])
            measure("balance_from_table", lambda: P.balance(holder["t"]))
            # X143 bitwise check at 100k: a digest of every float's bytes in the table.
            import dataclasses, hashlib, json as _json
            def _bits(v):
                if isinstance(v, (float, np.floating)):
                    return np.float64(v).tobytes().hex()
                if isinstance(v, np.ndarray):
                    return (v.dtype.str, v.shape, np.ascontiguousarray(v).tobytes().hex())
                if dataclasses.is_dataclass(v) and not isinstance(v, type):
                    return [_bits(getattr(v, f.name)) for f in dataclasses.fields(v)]
                if isinstance(v, dict):
                    return {str(k): _bits(x) for k, x in v.items()}
                if isinstance(v, (list, tuple)):
                    return [_bits(x) for x in v]
                return repr(v)
            t = holder["t"]
            parts = [_bits(t.rows)] + [_bits(getattr(t, name)) for name in ("band_note", "draws", "seed", "family_size", "min_expected_count", "dropped")]
            print(_json.dumps({"table_rows": len(t.rows), "table_sha256": hashlib.sha256(repr(parts).encode()).hexdigest()}), flush=True)
            continue
        import os
        if os.environ.get("X143_ONLY") and tag != os.environ["X143_ONLY"]:
            continue
        measure(tag, fn)
elif block == "balance_split":
    from cleverly.sensitivity import covariate_balance
    frame, truth = data.make("point", n=n, p=p, outcome="binary")
    eff = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(**truth.design)).identify(cleverly.ATE())
    res = timed_fit(lambda: eff.estimate(outcome_learner=l0("classification"), treatment_learner=l0("classification"), random_state=0))
    holder = {}
    measure("covariate_balance_only", lambda: (holder.setdefault("t", covariate_balance(res)), plt.figure())[1])
    measure("balance_from_table", lambda: P.balance(holder["t"]))
elif block == "balance_flagged":
    # treatment driven by every covariate, propensity learned from five columns: most stay unbalanced
    import pandas as pd
    from scipy.special import expit
    rng = np.random.default_rng(0)
    X = rng.normal(size=(n, p)); a = rng.binomial(1, expit(X @ np.full(p, 0.15)))
    y = rng.binomial(1, expit(0.3 * a + X[:, 0]))
    cols = [f"w{j:03d}" for j in range(p)]
    frame = pd.DataFrame(X, columns=cols); frame["A"] = a; frame["Y"] = y
    eff = cleverly.CausalStudy(frame, design=cleverly.PointTreatment(outcome="Y", treatment="A", adjustment=tuple(cols))).identify(cleverly.ATE())
    res = timed_fit(lambda: eff.estimate(outcome_learner=l0("classification"), treatment_learner=l0("classification"), random_state=0))
    measure("balance_flagged", lambda: P.balance(res))
    measure("balance_flagged_page1", lambda: P.balance(res, page=1))
