"""X151-F1 development study D2 (plan rev 5.1, section 4): library fits, the components every candidate reads.

D1's driver (`../d1/d1.py`) with these changes: the 61 cells of `cells.py` (D1's 57 and four
added, R raised where section 4 "R" says); seeds `SeedSequence([crc32("d2:" + cell), rep])`; the
`mix30` law; the ATT truth of the laws whose propensity reads only cluster membership (`mix6`,
`mix30`, `attc`) set equal to the ATE, as D1's own comment says it is (D1's `point_truth` took the
covariate propensity there and recorded 0.14410 for 0.14461; D1 gated no ATT reading); and, per
replicate and estimand, the scalars of `family.components` including `Tw` (`pw`, `tw_T`, `tw_c`,
`tw_nu`, `nmulti`) and Ktest's branch (`kt_branch`), in place of D1's 165 per-candidate readouts.
`rules.py` computes the seven candidates and the G4 mutations from these scalars; `d2_select.py`
applies the rule. The library is cleverly-tmle `7fec4e78`, D1's commit.

Usage (see brief.md; every command sets the five thread variables to 1 itself):
  python d2.py run --out DIR [--shard i/k] [--jobs J]      # the run (refuses --reps/--cells without --smoke)
  python d2.py run --out DIR --smoke [--cells a,b] [--reps R] [--seed-prefix P]
  python d2.py status --out DIR [--shard i/k]
  python d2.py plan [--shard i/k]                           # the unit list a shard runs, with its cost
  python d2.py truths                                       # recompute truths.json (committed)

Sharded and resumable: a cell's replicates are cut into units of 250; each unit is written
atomically (temporary file, then rename) to DIR/<cell>/<a>-<b>.npz once done, and a restart skips
every unit whose file exists: the checkpoint is the (cell, unit) file. `--shard i/k` takes the
i-th (1-based) of k cost-balanced sets of units.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
           "NUMEXPR_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse  # noqa: E402
import json  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
import warnings  # noqa: E402
import zlib  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
S1 = os.path.join(HERE, "..", "..", "..", "studies", "S1-cluster-mass")
sys.path.insert(0, HERE)
sys.path.insert(0, S1)

import cells as C  # noqa: E402  (d2/cells.py: HERE is first on the path)
import family as F  # noqa: E402  (d2/family.py)
from _law import COV, Q_bin, expit, g_true  # noqa: E402  (S1's law)

CLEVERLY_COMMIT = "7fec4e78"
# "boundary": the library reports no SE, CI or df because psi lies on or outside the parameter's range
# (a yes/no mean at 0 or 1, seen in ltmle_re+ at J = 5). The candidates are still read from the curve.
LABEL_VOCAB = ("supported", "experimental", "few_cluster_plugin", "no_cluster_variance_plugin", "boundary",
               "other")
TRUTHS_PATH = os.path.join(HERE, "truths.json")
DEFAULT_UNIT = 250
# relative CPU cost of one replicate per cell kind, measured on D1's run (point 0.145 s, LTMLE
# 0.101 s, JK1 0.162 s a replicate; declaration.md, "Cost"); used only to balance shards
COST = {"point": 1.0, "ltmle": 0.70, "jk1": 1.12}


# ------------------------------------------------------------------------------- designs
def _giant(s, n=C.N):
    k = int(round(n * s))
    return np.r_[k, np.ones(n - k, int)]


def _renorm(m, n=C.N):
    return np.maximum(1, np.round(m / m.sum() * n)).astype(int)


def sizes(design, rng):
    """Cluster sizes of one replicate (random designs draw from `rng`)."""
    if design.startswith("giant"):
        return _giant(float(design[5:]))
    if design == "fewlarge":       # S1: 4 clusters of 15%, 96 sharing 40%
        big = np.full(4, int(0.15 * C.N)); rest = C.N - big.sum(); small = np.full(96, rest // 96)
        small[: rest - small.sum()] += 1
        return np.r_[big, small]
    if design == "tenlarge":       # S1: 10 clusters of 5%, 100 of 10 rows
        return np.r_[np.full(10, C.N // 20), np.full(100, C.N // 200)]
    if design.startswith("equal") and "x" in design:   # equal12x15: 12 clusters of 15 rows
        J, m = design[5:].split("x")
        return np.full(int(J), int(m))
    if design == "equal201":       # 201 x 10 rows (n = 2,010): exactly equal, for rule 1's identity
        return np.full(201, 10)
    if design.startswith("equal"):
        J = int(design[5:]); base = np.full(J, C.N // J); base[: C.N - base.sum()] += 1
        return base
    if design == "slack10":        # K0 = 8.67
        return np.r_[250, np.full(9, 100)]
    if design == "floor9":
        return np.full(9, 10)
    if design == "floor10":
        return np.full(10, 10)
    if design == "ltmle5":         # K0 = 4.5, I = 1.016
        return np.array([600, 400, 400, 400, 200])
    if design == "psu_giant0.5":   # JK1: one PSU of 1,000 and 40 of 25
        return np.r_[1000, np.full(40, 25)]
    if design.startswith("geom_J"):
        J = int(design[6:]); return _renorm(rng.geometric(J / C.N, J).astype(float))
    if design.startswith("lnorm"):
        sig, J = design[5:].split("_J"); J = int(J)
        return _renorm(np.exp(rng.normal(0, float(sig), J)))
    if design.startswith("pois20_J"):
        J = int(design[8:]); return _renorm(np.maximum(1, rng.poisson(20, J)).astype(float))
    if design == "unif2_18_J10":   # few-cluster-point-estimands' size law, not renormalised
        return rng.integers(2, 19, 10)
    raise ValueError(design)


# ------------------------------------------------------------------------------- point laws
def _lin(W):
    return 0.6 * W[:, 0] - 0.5 * W[:, 2] + 0.3 * W[:, 4]


def _clip(p):
    return np.clip(p, 0.08, 0.92)


def _lq(a, W):
    p = Q_bin(a, W); return np.log(p / (1 - p))


def point_draw(cell, rng):
    """One replicate of a point cell: (frame, covariates, cluster codes, weights)."""
    law = cell["law"]
    sz = sizes(cell["design"], rng)
    J = sz.size; n = int(sz.sum()); cl = np.repeat(np.arange(J), sz)
    W = rng.normal(size=(n, 6))
    off = np.zeros(n); v = None
    if law in ("iid", "jk1_iid"):
        A = rng.binomial(1, g_true(W))
    elif law == "re":
        A = rng.binomial(1, g_true(W)); off = rng.normal(scale=C.TAU, size=J)[cl]
    elif law == "re+":
        A = rng.binomial(1, g_true(W))
        b0 = rng.normal(scale=C.RE_PLUS["tau0"], size=J)
        b1 = C.RE_PLUS["lam"] * b0 + rng.normal(scale=C.RE_PLUS["tau1"], size=J)
        off = b0[cl] + b1[cl] * A
    elif law in ("ct", "ct+") or law.startswith("ctk"):
        V = rng.normal(size=J)
        if law.startswith("ctk"):
            k = int(law[3:]); Ag = np.zeros(J, int); Ag[rng.permutation(J)[:k]] = 1
        else:
            Ag = rng.binomial(1, expit(C.CT_ALPHA * V))
        tau = C.CT_PLUS["tau0"] if law == "ct+" else C.TAU
        A = Ag[cl]; off = C.CT_BETA * V[cl] + rng.normal(scale=tau, size=J)[cl]; v = V[cl]
    elif law == "cv":
        V = rng.normal(size=J)
        A = rng.binomial(1, _clip(expit(_lin(W) + C.CV_GAMMA * V[cl]))); off = C.CT_BETA * V[cl]; v = V[cl]
    elif law == "cvp":
        o = rng.normal(scale=C.CVP_SD, size=J)
        A = rng.binomial(1, _clip(expit(_lin(W) + o[cl]))); v = o[cl]
    elif law in ("mix6", "mix30"):
        k, hi, lo = C.MIX if law == "mix6" else C.MIX30; h = np.zeros(J, bool); h[rng.permutation(J)[:k]] = True
        A = rng.binomial(1, np.where(h[cl], hi, lo)); v = h[cl].astype(float)
    elif law == "attc":
        hi, lo = C.ATT_CONC; big = cl == int(np.argmax(sz))
        A = rng.binomial(1, np.where(big, hi, lo)); v = big.astype(float)
    else:
        raise ValueError(law)
    Y = rng.binomial(1, expit(_lq(A, W) + off)).astype(float)
    d = pd.DataFrame(W, columns=list(COV)); cov = list(COV)
    if v is not None:
        d["v"] = v; cov.append("v")
    d["A"] = A; d["Y"] = Y; d["cl"] = cl
    wt = cell.get("weights")
    w = np.ones(n) if wt is None else np.where(cl == 0, 10.0, 1.0) if wt == "w10" else 1.0 / sz[cl]
    d["w"] = w
    return d, cov, cl, w


def point_truth(law, n=2_000_000, seed=20261207):
    """ATE, EY1, EY0, ATT per row with cluster effects drawn per row (sizes are not informative)."""
    rng = np.random.default_rng(seed)
    W = rng.normal(size=(n, 6)); off1 = off0 = np.zeros(n); g = g_true(W)
    if law == "re":
        b = rng.normal(scale=C.TAU, size=n); off1 = off0 = b
    elif law == "re+":
        b0 = rng.normal(scale=C.RE_PLUS["tau0"], size=n)
        b1 = C.RE_PLUS["lam"] * b0 + rng.normal(scale=C.RE_PLUS["tau1"], size=n)
        off0 = b0; off1 = b0 + b1
    elif law in ("ct", "ct+") or law.startswith("ctk"):
        V = rng.normal(size=n); tau = C.CT_PLUS["tau0"] if law == "ct+" else C.TAU
        off1 = off0 = C.CT_BETA * V + rng.normal(scale=tau, size=n)
        g = np.full(n, 0.5) if law.startswith("ctk") else expit(C.CT_ALPHA * V)
    elif law == "cv":
        V = rng.normal(size=n); off1 = off0 = C.CT_BETA * V; g = _clip(expit(_lin(W) + C.CV_GAMMA * V))
    elif law == "cvp":
        g = _clip(expit(_lin(W) + rng.normal(scale=C.CVP_SD, size=n)))
    elif law in ("mix6", "mix30", "attc"):
        g = np.ones(n)
    # mix6, mix30, attc: the propensity reads only cluster membership, independent of (W, Y^a), so
    # the ATT equals the ATE exactly (g constant above; D1 left g = g_true(W) here); ctk likewise
    # (complete cluster randomisation)
    p1 = expit(_lq(1, W) + off1); p0 = expit(_lq(0, W) + off0)
    return {"ate": float(np.mean(p1 - p0)), "ey1": float(p1.mean()), "ey0": float(p0.mean()),
            "att": float(np.sum(g * (p1 - p0)) / g.sum())}


# ------------------------------------------------------------------------------- learners, fits
def learners():
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import PolynomialFeatures
    q = make_pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False), LogisticRegression(max_iter=2000))
    return q, LogisticRegression(max_iter=2000)      # S1 "Learners"


def _lib_row(e):
    from cleverly.exceptions import CapabilityError
    try:
        e.std_error
    except CapabilityError:
        # psi on the boundary: the library withholds SE, CI and df; record psi and the label only
        nan = np.nan
        return {"psi": float(e.psi), "lib_var": nan, "lib_se": nan, "lib_lo": nan, "lib_hi": nan, "lib_df": nan,
                "lib_label": LABEL_VOCAB.index("boundary"),
                "lib_floor": float(e.estimand_floor) if e.estimand_floor is not None else nan,
                "lib_J": float(e.floor_count) if e.floor_count is not None else float(e.n_clusters or nan)}
    lab = str(e.support.label)
    df = e.reference_df
    rep = getattr(e, "replicate", None)
    if rep is not None:
        df = rep.df
    return {"psi": float(e.psi), "lib_var": float(e.variance) if e.variance is not None else np.nan,
            "lib_se": float(e.std_error) if e.std_error is not None else np.nan,
            "lib_lo": float(e.ci[0]) if e.ci is not None else np.nan,
            "lib_hi": float(e.ci[1]) if e.ci is not None else np.nan,
            "lib_df": float(df) if df is not None else np.inf,
            "lib_label": LABEL_VOCAB.index(lab) if lab in LABEL_VOCAB else len(LABEL_VOCAB) - 1,
            "lib_floor": float(e.estimand_floor) if e.estimand_floor is not None else np.nan,
            "lib_J": float(e.floor_count) if e.floor_count is not None else float(e.n_clusters or np.nan)}


def fit_point(cell, d, cov, rep):
    from cleverly.estimators import TMLE
    q, g = learners()
    kw = {"weights": "w"} if cell.get("weights") else {}
    data = d
    if cell["kind"] == "jk1":
        from cleverly import ReplicateDesign
        from cleverly.data import CausalData
        J = int(d["cl"].max()) + 1; cl = d["cl"].to_numpy(); cols = {}
        for j in range(J):
            cols[f"r{j}"] = np.where(cl == j, 0.0, J / (J - 1)) * d["w"].to_numpy()
        d = pd.concat([d, pd.DataFrame(cols, index=d.index)], axis=1)
        data = CausalData.from_frame(d, outcome="Y", treatment="A", covariates=cov, weights="w", id="cl",
                                     replicates=ReplicateDesign(columns=tuple(cols), type="JK1"))
        res = TMLE(outcome_learner=q, treatment_learner=g, random_state=rep, estimands=tuple(cell["estimands"])).fit(data)
    else:
        res = TMLE(outcome_learner=q, treatment_learner=g, random_state=rep, estimands=tuple(cell["estimands"])).fit(
            data, outcome="Y", treatment="A", covariates=cov, id="cl", **kw)
    return res.single()


def point_inputs(cell, r, d, cl, w):
    """Per estimand: (curve, components inputs). Section 3 "Estimand families": binary point."""
    A = d["A"].to_numpy().astype(bool)
    c = w / w.mean()
    fl = r.fluctuations["mean"].targeted.arms
    Q1, Q0 = np.asarray(fl[1.0], float), np.asarray(fl[0.0], float)
    out = {}
    for name in cell["estimands"]:
        ic = np.asarray(r.influence_curves[name], float); psi = float(r[name].psi)
        if name == "att":
            centring = w * A
            parts = [(ic * A, w * A), (ic * ~A, w * ~A)]
        else:
            centring = w
            P = c * ({"ate": Q1 - Q0, "ey1": Q1, "ey0": Q0}[name] - psi)
            R = ic - P
            parts = [(R * A, w * A), (R * ~A, w * ~A), (P, w)]
        out[name] = dict(ic=ic, cl=cl, w=w, centring=centring, arms=[A, ~A], tests=[A], v3a_parts=parts)
    return out


# ------------------------------------------------------------------------------- LTMLE
_LT = {}


def _ltmle_mod():
    if not _LT:
        import cleverly
        root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(cleverly.__file__))))
        sys.path.insert(0, root)
        from tests.studies import clustered_longitudinal_laws as law
        from tests.studies import few_cluster_floor_ltmle as fl
        _LT.update(law=law, fl=fl)
    return _LT["law"], _LT["fl"]


def ltmle_draw(cell, rng, seed):
    """The few-cluster-floor-cross-fitted-ltmle end-of-study law at the cell's sizes.

    iid: no cluster component (delta 0); re: the floor study's scaled latent; re+: no latent, but a
    logit-scale cluster offset on the last outcome, `b0 + b1 A1` with `b0 ~ N(0, tau0^2)` and
    `b1 = lam b0 + N(0, tau1^2)` (cells.LTMLE_RE_PLUS, set in the smoke so the curve ICC lies in
    [0.2, 0.3]); its truths are `ltmle_offset_truth`'s, not make_longitudinal's."""
    law, _ = _ltmle_mod()
    from cleverly.datasets import make_longitudinal
    from cleverly.datasets.longitudinal import _outcome_probability
    sz = sizes(cell["design"], rng); J = sz.size; n = int(sz.sum()); ids = np.repeat(np.arange(J), sz)
    kind = cell["law"].removeprefix("ltmle_")
    latent, delta = {"iid": ("scaled", 0.0), "re": ("scaled", law.DELTA), "re+": ("scaled", 0.0)}[kind]
    frame, truth = make_longitudinal(n=n, seed=seed, censoring=True, backend="pandas")
    a1 = frame["A1"].to_numpy().astype(int)
    p = _outcome_probability(frame["W1"].to_numpy(), frame["W2"].to_numpy(), np.nan_to_num(frame["L2"].to_numpy()),
                             frame["A1"].to_numpy(), np.nan_to_num(frame["A2"].to_numpy()))
    if kind == "re+":
        P = C.LTMLE_RE_PLUS
        b0 = rng.normal(scale=P["tau0"], size=J); b1 = P["lam"] * b0 + rng.normal(scale=P["tau1"], size=J)
        p = expit(np.log(p / (1 - p)) + b0[ids] + b1[ids] * a1)
        truth = ltmle_offset_truths()
    u = law.cluster_latents(latent, J, seed)[ids, a1]
    y = (law.child_stream(seed, law.OUTCOME_STREAM).random(n) < law.perturbed_probability(p, u, delta)).astype(float)
    frame["Y"] = np.where(frame["Y"].notna().to_numpy(), y, np.nan)
    frame["id"] = ids.astype(float)
    return frame, truth, ids


_LT_TRUTH = {}


def ltmle_offset_truths(nodes=48, zpts=1601):
    """Regimen means of the LTMLE `re+` law: make_longitudinal's Gauss-Hermite rule over W1, W2 and
    L2's noise (`nodes` per dimension, as `longitudinal_truth`), and for the regimen's logit offset
    (SD tau0 under `never`, sqrt((1 + lam)^2 tau0^2 + tau1^2) under `always`) a trapezoid rule on
    `zpts` points over [-8, 8] standard deviations: Gauss-Hermite in that dimension is off by 0.008
    at the offset SDs used. At SD 0 it is longitudinal_truth."""
    if not _LT_TRUTH:
        from cleverly.datasets.longitudinal import _L2, _outcome_probability
        P = C.LTMLE_RE_PLUS
        pts, wts = np.polynomial.hermite_e.hermegauss(nodes)
        wts = wts / np.sqrt(2.0 * np.pi)
        w1 = pts.reshape(-1, 1, 1); w2 = pts.reshape(1, -1, 1); noise = pts.reshape(1, 1, -1)
        mass = (wts.reshape(-1, 1, 1) * wts.reshape(1, -1, 1) * wts.reshape(1, 1, -1)).ravel()
        z = np.linspace(-8, 8, zpts); wz = np.exp(-z * z / 2); wz[[0, -1]] /= 2; wz /= wz.sum()
        out = {}
        for lab, a, sd in (("never", 0.0, P["tau0"]),
                           ("always", 1.0, float(np.hypot((1 + P["lam"]) * P["tau0"], P["tau1"])))):
            pr = _outcome_probability(w1, w2, _L2["w1"] * w1 + _L2["a1"] * a + noise, a, a).ravel()
            lg = np.log(pr / (1 - pr))
            out[f"ey_regimen[{lab}]"] = float(sum(wk * np.sum(mass * expit(lg + sd * zk)) for zk, wk in zip(z, wz)))
        out["ate_regimen[always vs never]"] = out["ey_regimen[always]"] - out["ey_regimen[never]"]
        _LT_TRUTH.update(out)
    return dict(_LT_TRUTH)


def fit_ltmle(frame, J):
    from cleverly.longitudinal import LTMLE
    _, fl = _ltmle_mod()
    # few-cluster-floor-cross-fitted-ltmle's subject (few_cluster_floor_ltmle.subject), with the
    # two static regimens only
    settings = {"reference": fl.REFERENCE, "outcome_learner": fl.floor.ParametricQuasiBinomialGLM(numerical_separation=True),
                "pseudo_learner": fl.floor.ParametricQuasiBinomialGLM(numerical_separation=True),
                "treatment_learner": fl.floor.ParametricKnownMechanism("treatment"),
                "censoring_learner": fl.floor.ParametricKnownMechanism("censoring"),
                "n_folds": fl.folds(J), "learner_folds": fl.LEARNER_FOLDS, "g_bounds": fl.G_BOUNDS,
                "simultaneous": False, "max_iter": 100, "tol": 1e-10, "random_state": fl.RANDOM_STATE}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return LTMLE({"never": 0, "always": 1}, **settings).fit(frame, outcome="Y", id="id", **fl.NODES)


def ltmle_inputs(cell, r, frame, ids):
    a1 = frame["A1"].to_numpy(); a2 = frame["A2"].to_numpy(); c1 = frame["C1"].to_numpy()
    follow = {}
    for lab, val in (("always", 1.0), ("never", 0.0)):
        f1 = a1 == val
        follow[lab] = [f1, f1 & (c1 == 1.0) & (a2 == val)]   # the regime's follow indicator per node
    w = np.ones(ids.size)
    out = {}
    for name in cell["estimands"]:
        regs = ("always", "never") if name.startswith("ate_") else (name[name.index("[") + 1:-1],)
        arms = [f for rg in regs for f in follow[rg]]
        out[name] = dict(ic=np.asarray(r.influence_curves[name], float), cl=ids, w=w, centring=w, arms=arms,
                         tests=arms, v3a_parts=None)                          # V3a falls back to V3
    return out


# ------------------------------------------------------------------------------- one replicate
SEED_PREFIX = "d2:"   # D2's seeds; a smoke on disjoint seeds sets e.g. "d2smoke:" (--seed-prefix, smoke only)


def seed_seq(cell_name, rep):
    return np.random.SeedSequence([zlib.crc32((SEED_PREFIX + cell_name).encode()), rep])


def load_truths():
    with open(TRUTHS_PATH) as fh:
        return json.load(fh)


def one_rep(cell, rep, truths):
    """Fit one replicate; returns per-estimand dict rows (or an error string)."""
    ss = seed_seq(cell["name"], rep)
    rng = np.random.default_rng(ss)
    if cell["kind"] == "ltmle":
        seed = int(ss.generate_state(1, dtype=np.uint32)[0])
        frame, truth, ids = ltmle_draw(cell, rng, seed)
        r = fit_ltmle(frame, int(ids.max()) + 1)
        inputs = ltmle_inputs(cell, r, frame, ids)
        tr = {e: float(truth[e]) for e in cell["estimands"]}
    else:
        d, cov, cl, w = point_draw(cell, rng)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            r = fit_point(cell, d, cov, rep)
        inputs = point_inputs(cell, r, d, cl, w)
        law = cell["law"].removeprefix("jk1_")
        tr = {e: truths[law][e] for e in cell["estimands"]}
    rows = {}
    for name, inp in inputs.items():
        e = r[name]
        lib = _lib_row(e)
        comp = F.components(**inp)
        floor = lib["lib_floor"] if np.isfinite(lib["lib_floor"]) else cell["floors"][name]
        if cell["kind"] == "jk1":
            floor = C.JK1_FLOOR
        rows[name] = dict(lib, truth=tr[name], floor=floor, J=comp["J"], I=comp["I"], rho=comp["rho"],
                          rej=float(comp["rej"]), smax=comp["smax"], fp=comp["fp"], pw=comp["pw"], tw_T=comp["tw_T"],
                          tw_c=comp["tw_c"], tw_nu=comp["tw_nu"], nmulti=comp["nmulti"], kt_branch=comp["kt_branch"],
                          var=comp["var"], K=comp["K"])
    return rows


SCALARS = ("psi", "truth", "lib_var", "lib_se", "lib_lo", "lib_hi", "lib_df", "lib_label", "lib_floor", "lib_J",
           "floor", "J", "I", "rho", "rej", "smax", "fp", "pw", "tw_T", "tw_c", "tw_nu", "nmulti", "kt_branch")


def run_unit(args):
    """Fit replicates [a, b) of a cell and write DIR/<cell>/<a>-<b>.npz atomically."""
    out, name, a, b, meta = args
    global SEED_PREFIX
    SEED_PREFIX = meta["seed_prefix"]
    cell = C.BY_NAME[name]
    path = os.path.join(out, name, f"{a:05d}-{b:05d}.npz")
    if os.path.exists(path):
        return name, a, b, 0.0, 0, "skip"
    truths = load_truths()
    E = len(cell["estimands"]); R = b - a
    arr = {s: np.full((R, E), np.nan) for s in SCALARS}
    arr["var"] = np.full((R, E, len(F.VARIANCES)), np.nan); arr["K"] = np.full((R, E, len(F.KCOLS)), np.nan)
    arr["cpu"] = np.zeros(R); errors = [""] * R
    t0 = time.process_time()
    for i, rep in enumerate(range(a, b)):
        t = time.process_time()
        try:
            rows = one_rep(cell, rep, truths)
            for j, est in enumerate(cell["estimands"]):
                row = rows[est]
                for s in SCALARS:
                    arr[s][i, j] = row[s]
                arr["var"][i, j] = row["var"]; arr["K"][i, j] = row["K"]
        except Exception as ex:  # recorded, never raised: a failed fit is a counted replicate
            errors[i] = f"{type(ex).__name__}: {str(ex)[:300]}"
        arr["cpu"][i] = time.process_time() - t
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + f".tmp{os.getpid()}"       # no .npz suffix: a reader's *.npz glob never sees it
    with open(tmp, "wb") as fh:
        np.savez_compressed(fh, reps=np.arange(a, b), errors=np.array(errors), meta=json.dumps({**meta, "cell": name}),
                            **arr)
    os.replace(tmp, path)
    return name, a, b, time.process_time() - t0, sum(1 for x in errors if x), "done"


# ------------------------------------------------------------------------------- units, shards
def units(cells, reps=None, unit=DEFAULT_UNIT):
    """(cell, a, b) units; with `reps`, the first `reps` replicates of each cell (smoke only)."""
    U = []
    for c in cells:
        R = c["R"] if reps is None else min(reps, c["R"])
        for a in range(0, R, unit):
            U.append((c["name"], a, min(R, a + unit)))
    return U


def unit_cost(u):
    c = C.BY_NAME[u[0]]
    return (u[2] - u[1]) * COST[c["kind"]]


def shard_units(U, i, k):
    """Greedy longest-first assignment of units to k shards; deterministic."""
    load = [0.0] * k; assign = [[] for _ in range(k)]
    for u in sorted(U, key=lambda u: (-unit_cost(u), u)):
        j = min(range(k), key=lambda j: (load[j], j))
        assign[j].append(u); load[j] += unit_cost(u)
    return sorted(assign[i - 1], key=lambda u: (u[0], u[1])), load


def _git(path, *args):
    try:
        return subprocess.run(["git", "-C", path, *args], capture_output=True, text=True, check=True).stdout.strip()
    except Exception:
        return ""


def provenance():
    import cleverly
    croot = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(cleverly.__file__))))
    # every plans file the run imports: this folder (d2/), the screen's cand3.py and S1's _law.py
    plans_paths = [HERE, os.path.join(HERE, "..", "screen", "cand3.py"), os.path.join(S1, "_law.py")]
    return {"plans_commit": _git(HERE, "rev-parse", "HEAD"),
            "plans_dirty": bool(_git(HERE, "status", "--porcelain", "--", *plans_paths)),
            "cleverly_commit": _git(croot, "rev-parse", "HEAD"),
            "cleverly_dirty": bool(_git(croot, "status", "--porcelain", "--", "src", "tests/studies")),
            "cleverly_path": cleverly.__file__,
            "cleverly_version": getattr(cleverly, "__version__", ""), "python": sys.version.split()[0],
            "numpy": np.__version__, "pandas": pd.__version__, "scipy": __import__("scipy").__version__,
            "sklearn": __import__("sklearn").__version__}


def select_cells(arg):
    if not arg:
        return list(C.CELLS)
    names = arg.split(",")
    bad = [n for n in names if n not in C.BY_NAME]
    if bad:
        raise SystemExit(f"unknown cells: {bad}")
    return [C.BY_NAME[n] for n in names]


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("cmd", choices=("run", "status", "plan", "truths"))
    p.add_argument("--out"); p.add_argument("--cells"); p.add_argument("--shard", default="1/1")
    p.add_argument("--jobs", type=int, default=1); p.add_argument("--reps", type=int)
    p.add_argument("--unit", type=int, default=DEFAULT_UNIT)
    p.add_argument("--smoke", action="store_true", help="allow a dirty tree or another cleverly commit")
    p.add_argument("--seed-prefix", default="d2:", help="smoke only: seeds crc32(prefix + cell), disjoint from D2's")
    a = p.parse_args(argv)
    if a.cmd == "truths":
        laws = sorted({c["law"].removeprefix("jk1_") for c in C.CELLS if c["kind"] != "ltmle"})
        T = {law: point_truth(law) for law in laws}
        T["ltmle_re+"] = ltmle_offset_truths()   # recorded; ltmle_draw recomputes the same values
        with open(TRUTHS_PATH, "w") as fh:
            json.dump(T, fh, indent=1, sort_keys=True)
        print(json.dumps(T, indent=1)); return
    i, k = map(int, a.shard.split("/"))
    U = units(select_cells(a.cells), a.reps, a.unit)
    mine, load = shard_units(U, i, k)
    if a.cmd == "plan":
        print(f"shard {i}/{k}: {len(mine)} units, {sum(u[2]-u[1] for u in mine)} replicates; loads {[round(x) for x in load]}")
        for u in mine:
            print(*u)
        return
    if a.cmd == "status":
        done = [u for u in mine if os.path.exists(os.path.join(a.out, u[0], f"{u[1]:05d}-{u[2]:05d}.npz"))]
        nd = sum(u[2] - u[1] for u in done); nt = sum(u[2] - u[1] for u in mine)
        print(f"shard {i}/{k}: units {len(done)}/{len(mine)}, replicates {nd}/{nt}")
        return
    meta = provenance()
    meta["seed_prefix"] = a.seed_prefix
    meta["study"] = "X151-F1 D2"
    if a.seed_prefix != "d2:" and not a.smoke:
        raise SystemExit("run guard: --seed-prefix is for smoke and pilot runs only (add --smoke)")
    if not a.smoke:
        if not meta["plans_commit"]:
            raise SystemExit(f"run guard: the plans files are not a git checkout at a recorded commit: {meta}")
        if meta["plans_dirty"] or meta["cleverly_dirty"] or not meta["cleverly_commit"].startswith(CLEVERLY_COMMIT):
            raise SystemExit(f"run guard: plans or cleverly files changed, or cleverly not at {CLEVERLY_COMMIT}: {meta}")
        if a.reps is not None or a.cells or a.unit != DEFAULT_UNIT:
            raise SystemExit("run guard: --reps, --cells and --unit are for smoke runs only (add --smoke)")
    if None in C.RE_PLUS.values() or None in C.CT_PLUS.values() or None in C.LTMLE_RE_PLUS.values():
        need = [u for u in mine if C.BY_NAME[u[0]]["law"] in ("re+", "ct+", "ltmle_re+")]
        if need:
            raise SystemExit("re+/ct+/LTMLE re+ parameters are not set in cells.py")
    os.makedirs(a.out, exist_ok=True)
    todo = [(a.out, *u, meta) for u in mine]
    print(f"{time.strftime('%H:%M:%S')} shard {i}/{k}: {len(mine)} units, jobs {a.jobs}, {meta}", flush=True)
    n_done = 0
    if a.jobs == 1:
        it = map(run_unit, todo)
    else:
        import multiprocessing as mp
        pool = mp.get_context("fork").Pool(a.jobs, maxtasksperchild=20)
        it = pool.imap_unordered(run_unit, sorted(todo, key=lambda t: -unit_cost(t[1:4])))
    for name, ua, ub, cpu, nerr, what in it:
        n_done += 1
        if what == "done":
            print(f"{time.strftime('%H:%M:%S')} {n_done}/{len(todo)} {name} {ua}-{ub} cpu/rep {cpu/(ub-ua):.3f}s errors {nerr}", flush=True)
    print(f"{time.strftime('%H:%M:%S')} shard {i}/{k} finished", flush=True)


if __name__ == "__main__":
    main()
