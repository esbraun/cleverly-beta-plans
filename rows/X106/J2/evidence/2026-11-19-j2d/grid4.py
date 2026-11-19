"""J2d stage 0, third grid: SDR and IPSI survival curves, modified treatment policies and regimen
working models. Usage: grid4.py N OUT.jsonl [FAMILY ...]

Families: surv2 (SDR and IPSI survival over T, R, folds, H), mtp (LTMLE and SDR with Shift policies
on continuous nodes over T, R, density bins B and folds), msm (LTMLE with a known regimen working
model, end of study and survival). Each family is warmed once at 1,000 rows (imports and first-use
caches stay outside the traced fits); recording as grid2.py.
"""
import gc, itertools, json, sys, time, tracemalloc, warnings
import numpy as np
from scipy.special import expit
sys.path.insert(0, ".")
from grid2_cases import Hs, horizons, settings, static, tilts  # noqa: E402
from tfix import make  # noqa: E402
from cleverly.interventions import Shift  # noqa: E402
from cleverly.longitudinal import IPSI, LTMLE, SDR  # noqa: E402
from cleverly.msm import MSM  # noqa: E402

n, out = int(sys.argv[1]), sys.argv[2]
families = sys.argv[3:] or ["surv2", "mtp", "msm"]
SHIFTS = [0.0, 0.2, -0.2, 0.4]


def build(c, n):
    T, R, folds, H = c["T"], c["R"], c["folds"], c["H"]
    survival = c["est"] in ("sdr_surv", "ipsi_surv") or c.get("surv", False)
    frame, tv = make(n, T, survival=survival)
    cols = dict(outcome=[f"Y{t}" for t in range(1, T + 1)] if survival else "Y",
                treatment=[f"A{t}" for t in range(1, T + 1)], baseline=["W1", "W2"], time_varying=tv)
    kw = settings(folds)
    if survival:
        kw["horizons"] = horizons(T, H)
    cls, regimens = LTMLE, static(R, T)
    if c["est"] == "sdr_surv":
        cls = SDR
    elif c["est"] == "ipsi_surv":
        cls, regimens = IPSI, tilts(R)
    elif c["est"] in ("mtp", "sdr_mtp"):
        rng = np.random.default_rng([20261114, 2])
        prev = np.zeros(n)
        for t in range(1, T + 1):
            frame[f"A{t}"] = 0.4 * frame["W1"].to_numpy() + 0.3 * prev + rng.normal(size=n)
            prev = frame[f"A{t}"].to_numpy()
        frame["Y"] = rng.binomial(1, expit(-0.4 + 0.2 * prev + 0.3 * frame["W1"].to_numpy())).astype(float)
        regimens = {f"shift{k}": Shift(SHIFTS[k], cap=None) for k in range(R)}
        cols["continuous_treatment"] = cols["treatment"]
        kw["density_bins"] = c["B"]
        cls = SDR if c["est"] == "sdr_mtp" else LTMLE
    elif c["est"] == "msm":
        regimens = static(R, T)
        doses = {label: float(np.sum(np.broadcast_to(np.asarray(v, dtype=float), (T,)))) for label, v in regimens.items()}

        def design(label, horizon, frame):
            return np.column_stack((np.ones(len(frame)), np.full(len(frame), doses[label])))
        kw["msm"] = MSM(design=design, terms=("intercept", "dose"), design_kind="known")
    engine = cls(regimens, **kw)
    return lambda: engine.fit(frame, **cols)


cases = []
if "surv2" in families:
    for est, T, R, folds in itertools.product(("sdr_surv", "ipsi_surv"), (2, 4, 8), (1, 2, 4), (1, 3)):
        for H in Hs(T):
            cases.append(dict(est=est, T=T, R=R, folds=folds, H=H))
if "mtp" in families:
    for est, T, R, B, folds in itertools.product(("mtp", "sdr_mtp"), (2, 4, 8), (1, 2, 4), (5, 10, 20), (1, 3)):
        cases.append(dict(est=est, T=T, R=R, folds=folds, H=1, B=B))
if "msm" in families:
    for T, R, folds, surv in itertools.product((2, 4, 8), (2, 4), (1, 3), (False, True)):
        for H in (Hs(T) if surv else [1]):
            cases.append(dict(est="msm", T=T, R=R, folds=folds, H=H, surv=surv))


def quiet(call):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return call()


warmed = set()
with open(out, "a") as fh:
    for c in cases:
        if c["est"] not in warmed:
            warmed.add(c["est"])
            try:
                quiet(build(dict(c, T=2, H=min(c["H"], 2)), 1000))
            except Exception:
                pass
        call = build(c, n)
        gc.collect(); tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]
        start = time.perf_counter(); status, err, result = "ok", None, None
        try:
            result = quiet(call)
        except Exception as e:
            status, err = "refused", f"{type(e).__name__}: {str(e)[:300]}"
        seconds = time.perf_counter() - start
        peak = tracemalloc.get_traced_memory()[1] - base
        del call
        gc.collect(); retained = tracemalloc.get_traced_memory()[0] - base
        tracemalloc.stop(); del result
        rec = dict(c, n=n, status=status, error=err, peak=peak, retained=retained, seconds=seconds)
        fh.write(json.dumps(rec) + "\n"); fh.flush()
        print(" ".join(f"{k}={v}" for k, v in c.items()), status, round(peak / 2**20, 1), round(retained / 2**20, 1),
              round(seconds, 1), (err or "")[:100], flush=True)
