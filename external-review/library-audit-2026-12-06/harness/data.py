"""Synthetic laws with known truths for the 2026-12-06 audit (plan section 4, "Data").

Every generator returns ``(frame, truth)``. ``frame`` is a pandas DataFrame; ``truth`` holds the
law's nuisance functions (so the oracle learners can compute them from the covariates) and the
true values of the standard estimands, computed by Monte Carlo over a fresh covariate draw of
``n_truth`` rows with their Monte Carlo standard errors.

Covariates (every family): ``p`` columns, 70% continuous (``x001`` ...), correlated through an
AR(1) latent with rho 0.5; 20% binary (``b001`` ...); 10% categorical (``c001`` ...) with 5 to 50
levels, held as pandas ``category`` of strings. ``big_category=True`` turns the last categorical
into a 1,000-level column (the stress variant). The nuisances read ``x001`` to ``x005``, ``b001``
and ``c001``, so p only widens the design. ``x001`` is continuous with distinct values, which the
oracle learners use to find each row (see ``learners.py``).

Overlap: ``"moderate"`` keeps every propensity in [0.05, 0.95], ``"weak"`` in [0.005, 0.995]
(a steeper index), by construction ``g = lo + (hi - lo) * expit(eta)``.

The functions are deliberately simple and fixed: the audit measures the library, so a law is a
known yardstick, never tuned to a result. Seeds: data uses ``seed``; the truth draw uses
``seed + 10_000_019`` so it is independent of the sample.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

TRUTH_SEED_OFFSET = 10_000_019
TRUTH_CHUNK = 200_000


def expit(x: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-x))


# --------------------------------------------------------------------------------------------
# Covariates
# --------------------------------------------------------------------------------------------


@dataclass(frozen=True)
class CovariateLayout:
    """Column names and types of a covariate block of width ``p``."""

    p: int
    big_category: bool = False

    @property
    def n_continuous(self) -> int:
        return max(5, round(0.7 * self.p))

    @property
    def n_binary(self) -> int:
        return max(1, round(0.2 * self.p))

    @property
    def n_categorical(self) -> int:
        return max(1, self.p - self.n_continuous - self.n_binary)

    @property
    def continuous(self) -> list[str]:
        return [f"x{j + 1:03d}" for j in range(self.n_continuous)]

    @property
    def binary(self) -> list[str]:
        return [f"b{j + 1:03d}" for j in range(self.n_binary)]

    @property
    def categorical(self) -> list[str]:
        return [f"c{j + 1:03d}" for j in range(self.n_categorical)]

    @property
    def columns(self) -> list[str]:
        return self.continuous + self.binary + self.categorical

    def levels(self, j: int) -> int:
        """Levels of categorical column ``j`` (0-based): 5 to 50, or 1,000 for the stress column."""
        k = self.n_categorical
        if self.big_category and j == k - 1:
            return 1000
        return 5 + (45 * j) // max(1, k - 1)

    @property
    def encoded_width(self) -> int:
        """Columns of the numeric design after one-hot encoding with a dropped reference level."""
        return (
            self.n_continuous
            + self.n_binary
            + sum(self.levels(j) - 1 for j in range(self.n_categorical))
        )


def covariates(n: int, layout: CovariateLayout, rng: np.random.Generator,
               categorical: str = "category") -> pd.DataFrame:
    """Draw ``n`` rows of the covariate block. ``categorical="codes"`` stores the categorical
    columns as their integer codes (``int16``) instead of pandas ``category`` of strings, for
    routes that do not ingest categorical columns (the same law: the nuisances read the codes)."""
    rho = 0.5
    scale = np.sqrt(1.0 - rho**2)
    cont = np.empty((n, layout.n_continuous), dtype=float)
    cont[:, 0] = rng.standard_normal(n)
    for j in range(1, layout.n_continuous):
        cont[:, j] = rho * cont[:, j - 1] + scale * rng.standard_normal(n)
    data: dict[str, Any] = {name: cont[:, j] for j, name in enumerate(layout.continuous)}
    for j, name in enumerate(layout.binary):
        threshold = -0.5 + (j % 5) * 0.25  # prevalences between about 0.3 and 0.7
        latent = 0.5 * cont[:, j % layout.n_continuous] + rng.standard_normal(n)
        data[name] = (latent > threshold).astype(np.int8)
    for j, name in enumerate(layout.categorical):
        levels = layout.levels(j)
        latent = 0.6 * cont[:, (j + 1) % layout.n_continuous] + 0.8 * rng.standard_normal(n)
        # Uneven level sizes: a probit-quantile cut of the latent, sharper in the middle.
        u = _norm_cdf(latent)
        codes = np.minimum((u**1.3 * levels).astype(np.int64), levels - 1)
        names = np.array([f"L{k}" for k in range(levels)], dtype=object)
        if categorical == "codes":
            data[name] = codes.astype(np.int16)
        else:
            data[name] = pd.Categorical.from_codes(codes, categories=list(names))
    return pd.DataFrame(data)


def _norm_cdf(x: np.ndarray) -> np.ndarray:
    from scipy.special import ndtr

    return ndtr(x)


def _cat_effect(frame: pd.DataFrame) -> np.ndarray:
    col = frame["c001"]
    codes = col.cat.codes.to_numpy() if isinstance(col.dtype, pd.CategoricalDtype) else col.to_numpy()
    return ((codes % 5) - 2) * 0.15


def signal(frame: pd.DataFrame) -> np.ndarray:
    """The baseline outcome index s(x)."""
    x = [frame[f"x{j:03d}"].to_numpy() for j in range(1, 6)]
    return (
        0.6 * x[0]
        - 0.4 * x[1]
        + 0.3 * x[2] * x[3]
        + 0.5 * np.sin(x[4])
        + 0.4 * frame["b001"].to_numpy()
        + _cat_effect(frame)
    )


def propensity_index(frame: pd.DataFrame) -> np.ndarray:
    """The treatment index eta(x) before the overlap map."""
    x1 = frame["x001"].to_numpy()
    x2 = frame["x002"].to_numpy()
    x3 = frame["x003"].to_numpy()
    return (
        0.5 * x1 - 0.5 * x2 + 0.3 * (x3**2 - 1.0) + 0.4 * frame["b001"].to_numpy() - 0.2
        + _cat_effect(frame)
    )


OVERLAP = {"moderate": (0.05, 0.95, 1.0), "weak": (0.005, 0.995, 2.5)}


# --------------------------------------------------------------------------------------------
# Truth container
# --------------------------------------------------------------------------------------------


@dataclass
class Truth:
    """Known nuisances and estimand truths of one law.

    Parameters
    ----------
    law : dict
        The generator's arguments.
    values : dict of str to float
        True estimand values (population, by Monte Carlo over ``n_truth`` fresh rows).
    mc_se : dict of str to float
        Monte Carlo standard error of each value.
    nuisances : dict of str to callable
        Functions of a frame (and, for an outcome regression, of a treatment value) that return
        the law's exact nuisance on each row: ``"g"`` returns P(A = 1 | X) for a binary
        treatment or the (n, K) arm probabilities for a multi-arm one, ``"Q"`` takes
        ``(frame, a)`` and returns E[Y | A = a, X].
    design : dict
        Keyword arguments for the matching cleverly design class (``PointTreatment`` and so on).
    key : str
        The continuous column with distinct values that identifies a row.
    sample_values : dict of str to float
        The same estimands averaged over the drawn sample's own covariates (no Monte Carlo
        error from X beyond the sample), for exact-identity probes.
    """

    law: dict[str, Any]
    values: dict[str, float]
    mc_se: dict[str, float]
    nuisances: dict[str, Callable[..., np.ndarray]] = field(default_factory=dict)
    design: dict[str, Any] = field(default_factory=dict)
    key: str = "x001"
    sample_values: dict[str, float] = field(default_factory=dict)
    notes: list[str] = field(default_factory=list)

    def summary(self) -> dict[str, Any]:
        """A JSON-ready record (no callables)."""
        return {
            "law": self.law,
            "values": self.values,
            "mc_se": self.mc_se,
            "sample_values": self.sample_values,
            "design": {k: v for k, v in self.design.items() if _jsonable(v)},
            "key": self.key,
            "notes": self.notes,
        }


def _jsonable(value: Any) -> bool:
    return isinstance(value, (str, int, float, bool, type(None), list, tuple, dict))


def _mc(fn: Callable[[pd.DataFrame, np.random.Generator], Mapping[str, np.ndarray]],
        layout: CovariateLayout, n_truth: int, seed: int) -> tuple[dict[str, float], dict[str, float]]:
    """Monte Carlo means and SEs of per-row contributions ``fn`` returns, in chunks."""
    rng = np.random.default_rng(seed + TRUTH_SEED_OFFSET)
    sums: dict[str, float] = {}
    sq: dict[str, float] = {}
    done = 0
    while done < n_truth:
        m = min(TRUTH_CHUNK, n_truth - done)
        frame = covariates(m, layout, rng)
        for name, contrib in fn(frame, rng).items():
            sums[name] = sums.get(name, 0.0) + float(np.sum(contrib))
            sq[name] = sq.get(name, 0.0) + float(np.sum(np.square(contrib)))
        done += m
    means = {k: v / n_truth for k, v in sums.items()}
    ses = {k: float(np.sqrt(max(sq[k] / n_truth - means[k] ** 2, 0.0) / n_truth)) for k in sums}
    return means, ses


def _sample_means(fn: Callable[[pd.DataFrame, np.random.Generator], Mapping[str, np.ndarray]],
                  frame: pd.DataFrame, seed: int) -> dict[str, float]:
    rng = np.random.default_rng(seed + 2 * TRUTH_SEED_OFFSET)
    return {k: float(np.mean(v)) for k, v in fn(frame, rng).items()}


def _contrasts(values: dict[str, float], ses: dict[str, float]) -> None:
    """Add ratio contrasts of the arm means (delta-method SEs ignore the arm correlation's sign
    conservatively by summing variances; the MC SEs are reported, never gated)."""
    if "ey1" in values and "ey0" in values and values["ey0"] > 0:
        e1, e0 = values["ey1"], values["ey0"]
        values["rr"] = e1 / e0
        ses["rr"] = float(np.hypot(ses["ey1"] / e0, e1 * ses["ey0"] / e0**2))
        if 0 < e1 < 1 and 0 < e0 < 1:
            values["or"] = (e1 / (1 - e1)) / (e0 / (1 - e0))
            ses["or"] = float("nan")


# --------------------------------------------------------------------------------------------
# Point treatment
# --------------------------------------------------------------------------------------------


def _binary_q(mu: np.ndarray) -> np.ndarray:
    return 0.05 + 0.9 * expit(mu - 0.3)


def _bounded_q(mu: np.ndarray) -> np.ndarray:
    return expit(0.5 * mu)


def point(
    n: int,
    p: int = 100,
    *,
    treatment: str = "binary",
    outcome: str = "binary",
    overlap: str = "moderate",
    big_category: bool = False,
    clusters: int | None = None,
    missing_outcome: bool = False,
    seed: int = 0,
    n_truth: int = 1_000_000,
    categorical: str = "category",
) -> tuple[pd.DataFrame, Truth]:
    """A point-treatment law.

    Parameters
    ----------
    n, p : int
        Rows and covariates.
    treatment : {"binary", "multi", "continuous"}
        Binary 0/1; three arms labelled 0, 1, 2; or a normal dose with mean m(x) and SD 1.
    outcome : {"binary", "continuous", "bounded"}
        Bernoulli with mean 0.05 + 0.9 expit(mu - 0.3); mu plus N(0, 1); or Beta with mean
        expit(mu / 2) and precision 10.
    overlap : {"moderate", "weak"}
        Propensity range (binary and multi-arm treatments).
    clusters : int or None
        Adds a ``cluster`` column (each row's cluster drawn uniformly from this many, so sizes
        vary) and a cluster effect that
        leaves E[Y | A, X] unchanged (an additive N(0, 0.5^2) effect for continuous outcomes, a
        mixing term for binary and bounded ones). The binary and bounded mixing gives a small
        intra-cluster correlation, so only the continuous outcome is a witness for a
        cluster-robust variance.
    missing_outcome : bool
        Adds ``R`` (1 = observed), MAR on x002 and A, and sets Y to NaN where R = 0.

    Returns
    -------
    frame, truth
        ``truth.values`` holds ``ey<a>`` per arm, ``ate`` (binary: ey1 - ey0; multi: ey1 - ey0
        and ``ate20`` = ey2 - ey0), ``rr``/``or`` where defined, ``att``/``atc`` for a binary
        treatment, ``ey`` (the natural-course mean); a continuous dose gets ``shift<d>`` for
        d in (0.5, 1.0), the mean under A + d. For a continuous dose ``sample_values`` draws a
        fresh dose per row, so they carry O(n^-1/2) noise: not an exact conditional parameter.
    """
    layout = CovariateLayout(p, big_category)
    rng = np.random.default_rng(seed)
    frame = covariates(n, layout, rng, categorical)
    lo, hi, steep = OVERLAP[overlap]

    def tau(f: pd.DataFrame) -> np.ndarray:
        return 1.0 + 0.5 * f["x001"].to_numpy() - 0.3 * f["b001"].to_numpy()

    def mu(f: pd.DataFrame, a: Any) -> np.ndarray:
        s = signal(f)
        if treatment == "continuous":
            a = np.asarray(a, dtype=float)
            return s + 0.5 * a + 0.2 * a * f["x001"].to_numpy()
        a = np.asarray(a, dtype=float)
        return s + a * tau(f) if treatment == "binary" else s + a * 0.5 * tau(f)

    def q(f: pd.DataFrame, a: Any) -> np.ndarray:
        m = mu(f, np.broadcast_to(a, (len(f),)) if np.ndim(a) == 0 else a)
        if outcome == "binary":
            return _binary_q(m)
        if outcome == "bounded":
            return _bounded_q(m)
        return m

    def g(f: pd.DataFrame) -> np.ndarray:
        eta = steep * propensity_index(f)
        if treatment == "binary":
            return lo + (hi - lo) * expit(eta)
        if treatment == "multi":
            logits = np.column_stack([np.zeros(len(f)), eta, -0.5 * eta + 0.3 * f["x004"].to_numpy()])
            soft = np.exp(logits - logits.max(axis=1, keepdims=True))
            soft /= soft.sum(axis=1, keepdims=True)
            return lo + (1 - 3 * lo) * soft
        raise ValueError("g is a density for a continuous treatment; use dose_mean")

    def dose_mean(f: pd.DataFrame) -> np.ndarray:
        return 0.5 * f["x001"].to_numpy() - 0.3 * f["x002"].to_numpy() + 0.3 * f["b001"].to_numpy()

    def draw_a(f: pd.DataFrame, r: np.random.Generator) -> np.ndarray:
        if treatment == "binary":
            return r.binomial(1, g(f)).astype(np.int8)
        if treatment == "multi":
            probs = g(f)
            u = r.random(len(f))[:, None]
            return (u > np.cumsum(probs, axis=1)).sum(axis=1).astype(np.int8)
        return dose_mean(f) + r.standard_normal(len(f))

    a_obs = draw_a(frame, rng)
    mean = q(frame, a_obs)
    if clusters:
        cl = rng.integers(0, clusters, n)
        frame["cluster"] = cl
        if outcome == "continuous":
            effect = rng.normal(0.0, 0.5, clusters)[cl]
            y = mean + effect + rng.standard_normal(n)
        else:
            v = rng.random(clusters)[cl]  # E[v] = 0.5, independent of (A, X)
            # E over v gives back the mean, and the mix stays strictly inside (0, 1).
            mixed = mean + 0.4 * (v - 0.5) * np.minimum(mean, 1 - mean)
            y = _draw_y(mixed, outcome, rng)
    else:
        y = mean + rng.standard_normal(n) if outcome == "continuous" else _draw_y(mean, outcome, rng)
    frame["A"] = a_obs
    frame["Y"] = y
    design: dict[str, Any] = {"outcome": "Y", "treatment": "A", "adjustment": layout.columns}
    if clusters:
        design["cluster"] = "cluster"
    if treatment == "continuous":
        design["treatment_kind"] = "continuous"
    if missing_outcome:
        r_prob = expit(1.5 - 0.5 * frame["x002"].to_numpy() + 0.3 * np.asarray(a_obs, dtype=float))
        observed = rng.binomial(1, r_prob).astype(np.int8)
        frame["R"] = observed
        frame.loc[observed == 0, "Y"] = np.nan
        design["missingness"] = "R"

    arms = [0, 1] if treatment == "binary" else [0, 1, 2] if treatment == "multi" else []

    def contributions(f: pd.DataFrame, r: np.random.Generator) -> dict[str, np.ndarray]:
        out: dict[str, np.ndarray] = {}
        if treatment == "continuous":
            a = draw_a(f, r)
            out["ey"] = q(f, a)
            for d in (0.5, 1.0):
                out[f"shift{d}"] = q(f, a + d)
            return out
        for arm in arms:
            out[f"ey{arm}"] = q(f, arm)
        out["ate"] = out["ey1"] - out["ey0"]
        if treatment == "multi":
            out["ate20"] = out["ey2"] - out["ey0"]
            gm = g(f)
            out["ey"] = sum(gm[:, k] * out[f"ey{k}"] for k in range(3))
        else:
            gm = g(f)
            out["ey"] = gm * out["ey1"] + (1 - gm) * out["ey0"]
            # ATT = E[g (Q1 - Q0)] / E[g]; the ratio is formed after averaging.
            out["_att_num"] = gm * out["ate"]
            out["_g"] = gm
            out["_atc_num"] = (1 - gm) * out["ate"]
        return out

    values, ses = _mc(contributions, layout, n_truth, seed)
    sample = _sample_means(contributions, frame, seed)
    for store in (values, sample):
        if "_g" in store:
            store["att"] = store["_att_num"] / store["_g"]
            store["atc"] = store["_atc_num"] / (1 - store["_g"])
    for store in (values, ses, sample):
        for k in [k for k in store if k.startswith("_")]:
            del store[k]
    _contrasts(values, ses)
    truth = Truth(
        law={"family": "point", "n": n, "p": p, "treatment": treatment, "outcome": outcome,
             "overlap": overlap, "big_category": big_category, "clusters": clusters,
             "missing_outcome": missing_outcome, "seed": seed, "categorical": categorical, "n_truth": n_truth},
        values=values,
        mc_se=ses,
        nuisances={"Q": q, "g": g} if treatment != "continuous" else {"Q": q, "dose_mean": dose_mean},
        design=design,
        sample_values=sample,
        notes=["att/atc MC SEs are not reported (ratio of means)."] if treatment == "binary" else [],
    )
    return frame, truth


def _draw_y(mean: np.ndarray, outcome: str, rng: np.random.Generator) -> np.ndarray:
    if outcome == "binary":
        return rng.binomial(1, mean).astype(np.int8)
    if outcome == "bounded":
        precision = 10.0
        return rng.beta(mean * precision, (1 - mean) * precision)
    raise ValueError(outcome)


# --------------------------------------------------------------------------------------------
# Longitudinal (5 nodes, 100 baseline covariates, 10 time-varying per node)
# --------------------------------------------------------------------------------------------


def longitudinal(
    n: int,
    p: int = 100,
    *,
    nodes: int = 5,
    time_varying: int = 10,
    outcome: str = "binary",
    censoring: bool = True,
    overlap: str = "moderate",
    seed: int = 0,
    n_truth: int = 400_000,
    categorical: str = "category",
) -> tuple[pd.DataFrame, Truth]:
    """A longitudinal law with binary treatment nodes ``A0``..``A{K-1}``, time-varying blocks
    ``L{t}_{j}`` before each node, optional retention indicators ``C{t}`` (1 = observed, drawn
    after node t's treatment), and an end-of-study outcome ``Y`` (NaN once censored).

    ``truth.values``: ``always`` and ``never`` (the static regime means, by simulation of the
    g-formula under the regime, without censoring) and their difference ``contrast``.
    """
    layout = CovariateLayout(p)
    rng = np.random.default_rng(seed)
    base = covariates(n, layout, rng, categorical)
    lo, hi, steep = OVERLAP[overlap]

    def simulate(f: pd.DataFrame, r: np.random.Generator, regime: int | None) -> dict[str, Any]:
        m = len(f)
        s = signal(f)
        cols: dict[str, Any] = {}
        prev_l = np.zeros((m, time_varying))
        prev_a = np.zeros(m)
        alive = np.ones(m, dtype=bool)
        for t in range(nodes):
            noise = r.standard_normal((m, time_varying))
            lt = 0.5 * prev_l + 0.3 * prev_a[:, None] + 0.2 * f["x001"].to_numpy()[:, None] + noise
            eta = steep * (0.4 * lt[:, 0] - 0.3 * f["x002"].to_numpy() + 0.5 * prev_a - 0.25)
            gt = lo + (hi - lo) * expit(eta)
            at = r.binomial(1, gt).astype(float) if regime is None else np.full(m, float(regime))
            for j in range(time_varying):
                cols[f"L{t}_{j + 1}"] = np.where(alive, lt[:, j], np.nan) if regime is None else lt[:, j]
            cols[f"A{t}"] = np.where(alive, at, np.nan) if regime is None else at
            if censoring and regime is None:
                keep = r.binomial(1, 1.0 - expit(-4.0 + 0.3 * lt[:, 1])).astype(bool)
                cols[f"C{t}"] = np.where(alive, keep.astype(float), np.nan)
                alive &= keep
            prev_l, prev_a = lt, at
        a_sum = sum(cols[f"A{t}"] if regime is not None else np.nan_to_num(cols[f"A{t}"]) for t in range(nodes))
        mu = s + 0.3 * a_sum + 0.4 * prev_l[:, 0]
        if outcome == "binary":
            mean = 0.05 + 0.9 * expit(0.5 * mu - 0.8)
            y = r.binomial(1, mean).astype(float)
        else:
            mean = mu
            y = mu + r.standard_normal(m)
        if regime is None:
            y = np.where(alive, y, np.nan)
        cols["Y"] = y
        cols["_mean"] = mean
        return cols

    observed = simulate(base, rng, None)
    observed.pop("_mean")
    frame = pd.concat([base, pd.DataFrame(observed, index=base.index)], axis=1)
    # Downstream nodes after censoring are NaN by construction; fill censored C's NaN with 0 so
    # the indicators are monotone and the frame has no NaN in a C column.
    for t in range(nodes):
        if censoring:
            frame[f"C{t}"] = frame[f"C{t}"].fillna(0.0).astype(np.int8)

    def contributions(f: pd.DataFrame, r: np.random.Generator) -> dict[str, np.ndarray]:
        state = r.bit_generator.state
        always = simulate(f, r, 1)["_mean"]
        r.bit_generator.state = state  # common random numbers across the two regimes
        never = simulate(f, r, 0)["_mean"]
        return {"always": always, "never": never, "contrast": always - never}

    values, ses = _mc(contributions, layout, n_truth, seed)
    design = {
        "outcome": "Y",
        "treatment": [f"A{t}" for t in range(nodes)],
        "baseline": layout.columns,
        "time_varying": [[f"L{t}_{j + 1}" for j in range(time_varying)] for t in range(nodes)],
    }
    if censoring:
        design["censoring"] = [f"C{t}" for t in range(nodes)]
    return frame, Truth(
        law={"family": "longitudinal", "n": n, "p": p, "nodes": nodes, "time_varying": time_varying,
             "outcome": outcome, "censoring": censoring, "overlap": overlap, "seed": seed, "categorical": categorical,
             "n_truth": n_truth},
        values=values, mc_se=ses, design=design,
        notes=["Regime truths ignore censoring (the estimand removes it)."],
    )


# --------------------------------------------------------------------------------------------
# Survival
# --------------------------------------------------------------------------------------------


def discrete_survival(
    n: int, p: int = 100, *, intervals: int = 20, overlap: str = "moderate", seed: int = 0,
    n_truth: int = 1_000_000, categorical: str = "category",
) -> tuple[pd.DataFrame, Truth]:
    """Discrete time to event on 1..``intervals``, binary baseline treatment ``A``, event hazard
    expit(-3.2 + 0.3 s(x) - 0.4 a + 0.02 t), censoring hazard expit(-4 + 0.2 x002),
    administrative end at ``intervals``. Columns ``T`` (time) and ``E`` (0 censored, 1 event).

    ``truth.values``: ``risk1_<t>`` and ``risk0_<t>`` (cumulative incidence at t under each arm)
    and ``rd_<t>`` for t in 5, 10, 15, 20.
    """
    layout = CovariateLayout(p)
    rng = np.random.default_rng(seed)
    frame = covariates(n, layout, rng, categorical)
    lo, hi, steep = OVERLAP[overlap]
    a = rng.binomial(1, lo + (hi - lo) * expit(steep * propensity_index(frame))).astype(np.int8)

    def hazard(f: pd.DataFrame, arm: Any, t: int) -> np.ndarray:
        return expit(-3.2 + 0.3 * signal(f) - 0.4 * np.asarray(arm, dtype=float) + 0.02 * t)

    time = np.full(n, intervals, dtype=np.int64)
    event = np.zeros(n, dtype=np.int8)
    open_ = np.ones(n, dtype=bool)
    ch = expit(-4.0 + 0.2 * frame["x002"].to_numpy())
    for t in range(1, intervals + 1):
        ev = open_ & (rng.random(n) < hazard(frame, a, t))
        time[ev] = t
        event[ev] = 1
        open_ &= ~ev
        cens = open_ & (rng.random(n) < ch)
        time[cens] = t
        open_ &= ~cens
    frame["A"] = a
    frame["T"] = time
    frame["E"] = event
    checkpoints = (5, 10, 15, 20)

    def contributions(f: pd.DataFrame, r: np.random.Generator) -> dict[str, np.ndarray]:
        out: dict[str, np.ndarray] = {}
        for arm in (0, 1):
            surv = np.ones(len(f))
            for t in range(1, intervals + 1):
                surv = surv * (1 - hazard(f, arm, t))
                if t in checkpoints:
                    out[f"risk{arm}_{t}"] = 1 - surv
        for t in checkpoints:
            if t <= intervals:
                out[f"rd_{t}"] = out[f"risk1_{t}"] - out[f"risk0_{t}"]
        return out

    values, ses = _mc(contributions, layout, n_truth, seed)
    return frame, Truth(
        law={"family": "discrete_survival", "n": n, "p": p, "intervals": intervals,
             "overlap": overlap, "seed": seed, "categorical": categorical, "n_truth": n_truth},
        values=values, mc_se=ses,
        design={"time": "T", "event": "E", "treatment": "A", "baseline": layout.columns},
    )


def continuous_survival(
    n: int, p: int = 100, *, overlap: str = "moderate", seed: int = 0, n_truth: int = 1_000_000,
    horizons: tuple[float, ...] = (0.5, 1.0, 2.0), categorical: str = "category",
) -> tuple[pd.DataFrame, Truth]:
    """Continuous time: Weibull (shape 1.5) event time with rate exp(-0.5 + 0.3 s(x) - 0.4 a),
    exponential censoring with rate 0.15, administrative end at 3. Nearly all times distinct.

    ``truth.values``: ``risk1_<h>``, ``risk0_<h>`` and ``rd_<h>`` at each horizon.
    """
    layout = CovariateLayout(p)
    rng = np.random.default_rng(seed)
    frame = covariates(n, layout, rng, categorical)
    lo, hi, steep = OVERLAP[overlap]
    a = rng.binomial(1, lo + (hi - lo) * expit(steep * propensity_index(frame))).astype(np.int8)
    k = 1.5

    def rate(f: pd.DataFrame, arm: Any) -> np.ndarray:
        return np.exp(-0.5 + 0.3 * signal(f) - 0.4 * np.asarray(arm, dtype=float))

    t_event = (-np.log(rng.random(n))) ** (1 / k) / rate(frame, a)
    t_cens = np.minimum(rng.exponential(1 / 0.15, n), 3.0)
    frame["A"] = a
    frame["T"] = np.minimum(t_event, t_cens)
    frame["E"] = (t_event <= t_cens).astype(np.int8)

    def contributions(f: pd.DataFrame, r: np.random.Generator) -> dict[str, np.ndarray]:
        out: dict[str, np.ndarray] = {}
        for h in horizons:
            for arm in (0, 1):
                out[f"risk{arm}_{h}"] = 1 - np.exp(-((rate(f, arm) * h) ** k))
            out[f"rd_{h}"] = out[f"risk1_{h}"] - out[f"risk0_{h}"]
        return out

    values, ses = _mc(contributions, layout, n_truth, seed)
    return frame, Truth(
        law={"family": "continuous_survival", "n": n, "p": p, "overlap": overlap, "seed": seed, "categorical": categorical,
             "n_truth": n_truth, "horizons": list(horizons)},
        values=values, mc_se=ses,
        design={"time": "T", "event": "E", "treatment": "A", "baseline": layout.columns,
                "grid": "continuous"},
    )


# --------------------------------------------------------------------------------------------
# Mediation
# --------------------------------------------------------------------------------------------


def mediation(
    n: int, p: int = 100, *, mediator: str = "binary", overlap: str = "moderate", seed: int = 0,
    n_truth: int = 1_000_000, categorical: str = "category",
) -> tuple[pd.DataFrame, Truth]:
    """Binary treatment, a binary mediator ``M`` (P(M = 1) = expit(0.5 a + 0.3 x001 - 0.2)) or
    five continuous mediators ``M1``..``M5`` (M_j = 0.4 a + 0.2 x00j + N(0, 1)), continuous
    outcome Y = s(x) + 0.5 a + 0.6 M (binary) or + 0.3 sum M_j, plus N(0, 1). No intermediate
    confounder, so natural and interventional effects coincide.

    ``truth.values``: ``total``, ``direct`` (0.5) and ``indirect`` on the difference scale.
    """
    layout = CovariateLayout(p)
    rng = np.random.default_rng(seed)
    frame = covariates(n, layout, rng, categorical)
    lo, hi, steep = OVERLAP[overlap]
    a = rng.binomial(1, lo + (hi - lo) * expit(steep * propensity_index(frame))).astype(float)
    s = signal(frame)
    if mediator == "binary":
        pm = expit(0.5 * a + 0.3 * frame["x001"].to_numpy() - 0.2)
        m = rng.binomial(1, pm).astype(np.int8)
        frame["M"] = m
        y = s + 0.5 * a + 0.6 * m + rng.standard_normal(n)
        mediators = ["M"]
    else:
        ms = [0.4 * a + 0.2 * frame[f"x{j:03d}"].to_numpy() + rng.standard_normal(n) for j in range(1, 6)]
        for j, col in enumerate(ms, start=1):
            frame[f"M{j}"] = col
        y = s + 0.5 * a + 0.3 * sum(ms) + rng.standard_normal(n)
        mediators = [f"M{j}" for j in range(1, 6)]
    frame["A"] = a.astype(np.int8)
    frame["Y"] = y

    def contributions(f: pd.DataFrame, r: np.random.Generator) -> dict[str, np.ndarray]:
        if mediator == "binary":
            x1 = f["x001"].to_numpy()
            indirect = 0.6 * (expit(0.5 + 0.3 * x1 - 0.2) - expit(0.3 * x1 - 0.2))
        else:
            indirect = np.full(len(f), 0.3 * 5 * 0.4)
        direct = np.full(len(f), 0.5)
        return {"direct": direct, "indirect": indirect, "total": direct + indirect}

    values, ses = _mc(contributions, layout, n_truth, seed)
    return frame, Truth(
        law={"family": "mediation", "n": n, "p": p, "mediator": mediator, "overlap": overlap,
             "seed": seed, "categorical": categorical, "n_truth": n_truth},
        values=values, mc_se=ses,
        design={"outcome": "Y", "treatment": "A", "mediators": mediators, "adjustment": layout.columns},
    )


FAMILIES: dict[str, Callable[..., tuple[pd.DataFrame, Truth]]] = {
    "point": point,
    "longitudinal": longitudinal,
    "discrete_survival": discrete_survival,
    "continuous_survival": continuous_survival,
    "mediation": mediation,
}


def make(family: str, **kwargs: Any) -> tuple[pd.DataFrame, Truth]:
    """Dispatch to a generator by family name (the cell spec's ``data.family``)."""
    return FAMILIES[family](**kwargs)


def design_bytes(frame: pd.DataFrame, truth: Truth) -> int:
    """Bytes of the largest float64 design a route builds at minimum: the encoded covariates
    plus the treatment column. Routes with wider designs (histories, pooled stacks) record their
    own figure."""
    p = int(truth.law.get("p", 0))
    layout = CovariateLayout(p, bool(truth.law.get("big_category", False)))
    width = layout.p if truth.law.get("categorical") == "codes" else layout.encoded_width
    return 8 * len(frame) * (width + 1)
