"""J2d rev 9 fit builders: one ``build(case, n)`` for every estimator and variant of the grid.

A case is a dict: ``est`` (below), ``T`` nodes, ``R`` regimens, ``folds``, ``H`` reported horizons
(the last ``H`` nodes, survival only), and optional ``J`` causes (1-3), ``P`` baseline columns,
``censor``, ``repeats``, ``boot``, ``n_jobs``, ``B`` density bins (0 means the default), ``k`` the
coin nodes of a policy path fit, ``levels`` treatment levels, ``outcome`` "glm" (default) or
"linear" (a least-squares outcome regression, for cells the GLM refused as singular).

est: ltmle_eos, ltmle_surv, sdr, sdr_surv, ipsi, ipsi_surv (iterated mean); mtp, sdr_mtp (Shift
policies on continuous nodes); msm (LTMLE with a known regimen working model; ``surv`` for a
survival outcome); learned (a learned regimen, T 2); hz_point (one-node hazard from
make_point_survival); hz_back (multi-node hazard with covariates after baseline); hz_path
(multi-node hazard without them, static regimens); hz_policy (hz_path plus one coin policy that
randomises the first ``k`` nodes and treats after); hz_separable (hz_point J 2 with two separable
arms beside two static arms).

Calibration learners only: GLM / logistic / linear regression.  ``default=True`` drops every
learner keyword so the default library runs (the learner-gap cells).
"""
import numpy as np
from scipy.special import expit
from sklearn.linear_model import LinearRegression, LogisticRegression

from cleverly.datasets import make_point_survival
from cleverly.interventions import Incremental, Shift, Stochastic
from cleverly.learners import GLM
from cleverly.longitudinal import IPSI, LTMLE, SDR, DynamicRegimen, LearnedRegimen, LongitudinalData
from cleverly.msm import MSM

from tfix import make

SEED = 20261114
DEFAULTS = dict(J=1, P=2, censor=False, repeats=1, boot=0, n_jobs=1, B=None, k=0, levels=2, surv=False, default=False, outcome="glm",
                density="binned", sim=False)
SHIFTS = [0.0, 0.2, -0.2, 0.4]
SURVIVAL = {"ltmle_surv", "sdr_surv", "ipsi_surv", "hz_back", "hz_path", "hz_policy"}


def logistic():
    return LogisticRegression(max_iter=1000)


class IndexLogistic(LogisticRegression):
    """Rev 11d: a logistic hazard that reads only the bin index (``bin_design = "index"``), as the MTP
    studies' oracle hazards do."""
    bin_design = "index"


def settings(case):
    hazard = case["est"].startswith("hz_")
    if case["default"]:
        kw = dict(n_folds=case["folds"], random_state=SEED)
    else:
        kw = dict(outcome_learner=logistic() if hazard else GLM(family="binomial"), treatment_learner=logistic(),
                  censoring_learner=logistic(), n_folds=case["folds"], random_state=SEED,
                  pseudo_learner=LinearRegression())
        if case["J"] > 1 and hazard:
            kw["competing_learner"] = logistic()
        if case["outcome"] == "linear" and not hazard:
            # the refits of cells the unpenalized GLM refused as singular (refit.py)
            kw["outcome_learner"] = LinearRegression()
    kw["simultaneous"] = bool(case["sim"])  # rev 11e: the band on (default False, as every earlier cell)
    if case["density"] == "index":  # rev 11d: the index-only bin design
        kw["treatment_learner"] = IndexLogistic(max_iter=1000)
    elif case["density"] == "classifier":  # rev 11d: the classifier density ratio
        kw["ratio"] = "classifier"
    if case["density"] != "binned":
        # rev 11d: the candidate guard (rev 11c) counts these routes as binned and would refuse the
        # calibration fits; the budget does not change the fit or the counts.
        kw["max_memory_bytes"] = 2**60
    if hazard:
        kw["survival_model"] = "hazard"
        kw.pop("pseudo_learner", None)
    if case["est"] == "hz_back" or case["est"] == "hz_separable":
        kw["targeting"] = "one_step"
        if not case["default"] and case["est"] == "hz_back":
            kw["pseudo_learner"] = LinearRegression()
    if case["repeats"] > 1:
        kw["repeats"] = case["repeats"]
    if case["boot"]:
        kw["n_bootstrap"] = case["boot"]
    if case["n_jobs"] != 1:
        kw["n_jobs"] = case["n_jobs"]
    return kw


def static(R, T, levels=2):
    top = levels - 1
    pats = {"always": top, "never": 0, "first": (top,) + (0,) * (T - 1), "last": (0,) * (T - 1) + (top,),
            "odd": tuple(top if t % 2 == 0 else 0 for t in range(T)),
            "even": tuple(0 if t % 2 == 0 else top for t in range(T)),
            "early": tuple(top if t < T // 2 else 0 for t in range(T)),
            "late": tuple(0 if t < T // 2 else top for t in range(T))}
    return dict(list(pats.items())[:R])


def tilts(R):
    return dict(list({"double": Incremental(2.0), "half": Incremental(0.5), "up": Incremental(1.5),
                      "down": Incremental(0.75)}.items())[:R])


def horizons(T, H):
    return list(range(T - H + 1, T + 1))


def Hs(T):
    return sorted({1, T // 2 or 1, T})


def coin(node, random):
    def density(history):
        out = np.zeros((len(history), 2))
        if random:
            out[:] = 0.5
        else:
            out[:, 1] = 1.0
        return out
    return Stochastic(density, f"coin {node}", density_kind="known")


_frames = {}


def _panel(n, T, survival, case):
    key = (n, T, survival, case["censor"], case["J"], case["P"], case["levels"])
    if key not in _frames:
        _frames.clear()
        _frames[key] = make(n, T, survival=survival, censor=case["censor"], causes=case["J"], extra=case["P"] - 2,
                            levels=case["levels"])
    frame, tv = _frames[key]
    return frame.copy(), tv


def _point(n, T, J, P):
    frame, _ = make_point_survival(n=n, seed=SEED, n_times=T, causes=J)
    extra = [f"X{k + 1}" for k in range(P - 2)]
    noise = np.random.default_rng([SEED, 5]).normal(size=(n, len(extra)))
    for k, name in enumerate(extra):
        frame[name] = noise[:, k]
    causes = {1: "relapse", 2: "death"} if J == 2 else None
    kw = dict(causes=causes) if causes else {}
    return LongitudinalData.from_time_to_event(frame, time="time", event="event", treatment="A",
                                               baseline=["W1", "W2"] + extra, grid=list(range(1, T + 1)), **kw)


def build(case, n):
    """Return (engine, call) for one fit; ``call()`` runs it."""
    case = {**DEFAULTS, **case}
    est, T, R, H, J = case["est"], case["T"], case["R"], case["H"], case["J"]
    kw = settings(case)
    if est in ("hz_point", "hz_separable"):
        data = _point(n, T, J, case["P"])
        kw["horizons"] = horizons(T, H)
        if est == "hz_separable":
            from cleverly.longitudinal import Separable
            regimens = {"a0": 0, "a1": 1, "sep": Separable(arms={"death": 0, "relapse": 1}, first="death"),
                        "pes": Separable(arms={"death": 1, "relapse": 0}, first="death")}
            if R in (2, 3):  # rev 10: fewer arms (a separable fit needs a static arm beside it)
                regimens = {k: regimens[k] for k in ("a0", "sep", "pes")[:R]}
        else:
            regimens = static(R, 1) if R <= 2 else None
        engine = LTMLE(regimens, **kw)
        return engine, lambda: engine.fit(data)
    survival = est in SURVIVAL or case["surv"]
    frame, tv = _panel(n, T, survival, case)
    nodes = range(1, T + 1)
    if survival and J >= 2:
        outcome = {"event": tuple(f"Y{t}" for t in nodes), "other": tuple(f"D{t}" for t in nodes)}
        if J == 3:
            outcome["third"] = tuple(f"E{t}" for t in nodes)
    else:
        outcome = [f"Y{t}" for t in nodes] if survival else "Y"
    cols = dict(outcome=outcome, treatment=[f"A{t}" for t in nodes],
                baseline=["W1", "W2"][:min(case["P"], 2)] + [f"X{k + 1}" for k in range(case["P"] - 2)],  # P 1: W1 only (rev 11c)
                time_varying=[[] for _ in nodes] if est in ("hz_path", "hz_policy") else tv)
    if case["censor"]:
        cols["censoring"] = [f"C{t}" for t in nodes]
    if survival:
        kw["horizons"] = horizons(T, H)
    cls, regimens = LTMLE, static(R, T, case["levels"])
    if est in ("sdr", "sdr_surv"):
        cls = SDR
    elif est in ("ipsi", "ipsi_surv"):
        cls, regimens = IPSI, tilts(R)
    elif est in ("mtp", "sdr_mtp"):
        rng = np.random.default_rng([SEED, 2])
        prev = np.zeros(n)
        for t in nodes:
            frame[f"A{t}"] = 0.4 * frame["W1"].to_numpy() + 0.3 * prev + rng.normal(size=n)
            prev = frame[f"A{t}"].to_numpy()
        frame["Y"] = rng.binomial(1, expit(-0.4 + 0.2 * prev + 0.3 * frame["W1"].to_numpy())).astype(float)
        regimens = {f"shift{k}": Shift(SHIFTS[k], cap=None) for k in range(R)}
        cols["continuous_treatment"] = cols["treatment"]
        if case["B"]:
            kw["density_bins"] = case["B"]
        cls = SDR if est == "sdr_mtp" else LTMLE
    elif est == "msm":
        doses = {label: float(np.sum(np.broadcast_to(np.asarray(v, dtype=float), (T,)))) for label, v in regimens.items()}

        def design(label, horizon, frame):
            return np.column_stack((np.ones(len(frame)), np.full(len(frame), doses[label])))
        kw["msm"] = MSM(design=design, terms=("intercept", "dose"), design_kind="known")
    elif est == "learned":
        regimens = LearnedRegimen()
    elif est == "hz_policy":
        regimens = dict(static(R, T))
        regimens["coin"] = DynamicRegimen("coin", tuple(coin(t, t <= case["k"]) for t in nodes))
    engine = cls(regimens, **kw)
    return engine, lambda: engine.fit(frame, **cols)
