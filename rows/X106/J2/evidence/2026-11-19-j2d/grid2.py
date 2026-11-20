"""J2d stage 0, second grid: traced peak and retained bytes per fit. Usage: grid2.py N OUT.jsonl [FAMILY ...]

Families: im (iterated-mean LTMLE end of study and survival, SDR, IPSI over T, R, folds, H),
extra (covariate width, censoring, competing causes, repeats, bootstrap at T = 4),
hz_point (single-node hazard), hz_back (multi-node hazard with covariates after baseline),
hz_path (multi-node hazard without them, static regimens: the deterministic path fits H17 never
guards). One process; a warm-up fit first; each fit after gc.collect() under a fresh tracemalloc
start. Records the counts and the bytes; a refused fit records the peak up to its refusal.
"""
import gc, itertools, json, sys, time, tracemalloc, warnings
import numpy as np
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly.learners import GLM
from cleverly.longitudinal import IPSI, LTMLE, SDR, LongitudinalData
from cleverly.interventions import Incremental
from cleverly.datasets import make_point_survival
sys.path.insert(0, ".")
from tfix import make

n, out = int(sys.argv[1]), sys.argv[2]
families = sys.argv[3:] or ["im", "extra", "hz_point", "hz_back", "hz_path"]
SEED = 20261114


def logistic():
    return LogisticRegression(max_iter=1000)


def settings(folds, hazard=False):
    kw = dict(outcome_learner=logistic() if hazard else GLM(family="binomial"), treatment_learner=logistic(),
              censoring_learner=logistic(), n_folds=folds, random_state=SEED, simultaneous=False,
              pseudo_learner=LinearRegression())
    if hazard:
        kw["survival_model"] = "hazard"
        del kw["pseudo_learner"]
    return kw


def static(R, T):
    regs = {"always": 1, "never": 0, "first": (1,) + (0,) * (T - 1), "last": (0,) * (T - 1) + (1,)}
    return dict(list(regs.items())[:R])


def tilts(R):
    return dict(list({"double": Incremental(2.0), "half": Incremental(0.5), "up": Incremental(1.5),
                      "down": Incremental(0.75)}.items())[:R])


def horizons(T, H):
    return list(range(T - H + 1, T + 1))


def Hs(T):
    return sorted({1, T // 2 or 1, T})


cases = []
if "im" in families:
    for est, T, R, folds in itertools.product(("ltmle_eos", "ltmle_surv", "sdr", "ipsi"), (2, 4, 8), (1, 2, 4), (1, 3)):
        for H in (Hs(T) if est == "ltmle_surv" else [1]):
            cases.append(dict(est=est, T=T, R=R, folds=folds, H=H))
if "extra" in families:
    for est in ("ltmle_eos", "ltmle_surv", "sdr", "ipsi"):
        H = 4 if est == "ltmle_surv" else 1
        base = dict(est=est, T=4, R=2, folds=3, H=H)
        cases += [dict(base, P=32), dict(base, censor=True), dict(base, repeats=2), dict(base, boot=3)]
    cases += [dict(est="ltmle_surv", T=4, R=2, folds=3, H=4, J=2), dict(est="ltmle_surv", T=4, R=2, folds=3, H=4, J=2, censor=True)]
    cases += [dict(est="ltmle_eos", T=8, R=2, folds=3, H=1, P=32), dict(est="ltmle_surv", T=8, R=1, folds=3, H=8, P=32)]
if "hz_point" in families:
    for T, R, folds, J in itertools.product((2, 4, 8), (1, 2), (1, 3), (1, 2)):
        for H in Hs(T):
            cases.append(dict(est="hz_point", T=T, R=R, folds=folds, H=H, J=J))
if "hz_back" in families:
    for T, R, folds in itertools.product((2, 4, 8), (1, 2, 4), (1, 3)):
        for H in Hs(T):
            cases.append(dict(est="hz_back", T=T, R=R, folds=folds, H=H))
if "hz_path" in families:
    for T, R, folds in itertools.product((2, 4, 8), (1, 2, 4), (1, 3)):
        for H in Hs(T):
            cases.append(dict(est="hz_path", T=T, R=R, folds=folds, H=H))

DEFAULTS = dict(J=1, P=2, censor=False, repeats=1, boot=0)
frames = {}


def build(case, n):
    est, T, R, folds, H, J, P, censor = (case[k] for k in ("est", "T", "R", "folds", "H", "J", "P", "censor"))
    if est == "hz_point":
        key = ("point", T, J)
        if key not in frames:
            frame, _ = make_point_survival(n=n, seed=SEED, n_times=T, causes=J)
            frames[key] = LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A",
                                                              baseline=["W1", "W2"], grid=list(range(1, T + 1)))
        kw = settings(folds, hazard=True)
        kw["horizons"] = horizons(T, H)
        engine = LTMLE(static(R, 1) if R <= 2 else None, **kw)
        data = frames[key]
        return lambda: engine.fit(data)
    survival = est in ("ltmle_surv", "hz_back", "hz_path")
    key = (T, survival, censor, J, P)
    if key not in frames:
        frames[key] = make(n, T, survival=survival, censor=censor, causes=J, extra=P - 2)
    frame, tv = frames[key]
    if J == 2:
        outcome = {"event": tuple(f"Y{t}" for t in range(1, T + 1)), "other": tuple(f"D{t}" for t in range(1, T + 1))}
    else:
        outcome = [f"Y{t}" for t in range(1, T + 1)] if survival else "Y"
    cols = dict(outcome=outcome, treatment=[f"A{t}" for t in range(1, T + 1)],
                baseline=["W1", "W2"] + [f"X{k + 1}" for k in range(P - 2)],
                time_varying=[[] for _ in range(T)] if est == "hz_path" else tv)
    if censor:
        cols["censoring"] = [f"C{t}" for t in range(1, T + 1)]
    kw = settings(folds, hazard=est.startswith("hz_"))
    if est == "hz_back":
        kw.update(targeting="one_step", pseudo_learner=LinearRegression())
    if case["repeats"] > 1:
        kw["repeats"] = case["repeats"]
    if case["boot"]:
        kw["n_bootstrap"] = case["boot"]
    if survival:
        kw["horizons"] = horizons(T, H)
    cls = {"ltmle_eos": LTMLE, "ltmle_surv": LTMLE, "sdr": SDR, "ipsi": IPSI, "hz_back": LTMLE, "hz_path": LTMLE}[est]
    engine = cls(tilts(R) if est == "ipsi" else static(R, T), **kw)
    return lambda: engine.fit(frame, **cols)


def quiet(call):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return call()


warm_frame, warm_tv = make(2000, 2)
quiet(lambda: LTMLE(static(2, 2), **settings(1)).fit(warm_frame, outcome="Y", treatment=["A1", "A2"],
                                                       baseline=["W1", "W2"], time_varying=warm_tv))
with open(out, "a") as fh:
    for case in cases:
        case = {**DEFAULTS, **case}
        call = build(case, n)
        gc.collect(); tracemalloc.start(); base = tracemalloc.get_traced_memory()[0]
        start = time.perf_counter(); status = "ok"; err = None
        try:
            result = quiet(call)
        except Exception as e:
            status, err, result = "refused", f"{type(e).__name__}: {str(e)[:300]}", None
        seconds = time.perf_counter() - start
        peak = tracemalloc.get_traced_memory()[1] - base
        del call
        gc.collect(); retained = tracemalloc.get_traced_memory()[0] - base
        tracemalloc.stop()
        del result
        rec = dict(case, n=n, status=status, error=err, peak=peak, retained=retained, seconds=seconds)
        fh.write(json.dumps(rec) + "\n"); fh.flush()
        print(" ".join(f"{k}={case[k]}" for k in case), status, round(peak / 2**20, 1), round(retained / 2**20, 1),
              round(seconds, 1), (err or "")[:80], flush=True)
