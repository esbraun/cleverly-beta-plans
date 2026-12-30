"""Run in each worktree, giving a separate JSON path and optionally the base JSON."""

import sys, json, hashlib, warnings
from typing import Any
from pathlib import Path
import cleverly
import numpy as np
import pandas as pd
from scipy.special import expit
from sklearn.base import BaseEstimator, RegressorMixin, ClassifierMixin
from cleverly.longitudinal import LTMLE, SDR, BlipProjection
from cleverly.msm import MSM
from tests.unit import (
    test_hazard_msm as hazard,
    test_longitudinal_policy_msm as policy,
    test_blip_projection_exact as blip,
)

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.simplefilter("ignore")
a0, sh = -0.15, 0.8


class _M(BaseEstimator):
    def fit(self, X, y, sample_weight=None):
        X = np.asarray(X, float)
        y = np.asarray(y, float)
        w = np.ones(len(y)) if sample_weight is None else np.asarray(sample_weight, float)
        self.classes_ = np.array([0, 1])
        u, i = np.unique(X.round(9), axis=0, return_inverse=True)
        i = i.ravel()
        self.t_ = dict(zip(map(tuple, u), np.bincount(i, w * y) / np.bincount(i, w)))
        self.g_ = np.average(y, weights=w)
        return self

    def _m(self, X):
        u, i = np.unique(np.asarray(X, float).round(9), axis=0, return_inverse=True)
        return np.array([self.t_.get(tuple(r), self.g_) for r in u])[i.ravel()]


class R(RegressorMixin, _M):
    def predict(self, X):
        return self._m(X)


class C(ClassifierMixin, _M):
    def predict_proba(self, X):
        p = self._m(X)
        return np.column_stack([1 - p, p])

    def predict(self, X):
        return (self._m(X) > 0.5).astype(int)


P = {"never": (0, 0), "always": (1, 1)}


def pl(W, A1):
    return expit(-0.2 + 0.6 * W + 0.8 * A1)


def py(S, W, A1, L, A2):
    return expit(-0.5 + 0.7 * W + 0.4 * A1 + 0.5 * A2 + 0.6 * L + 0.3 * S)


def law(n, g):
    S = (g.random(n) < 0.2).astype(int)
    W = g.integers(-1, 2, n)
    a = a0 + sh * S + 0.6 * W
    A1 = (g.random(n) < expit(a)).astype(int)
    L = (g.random(n) < pl(W, A1)).astype(int)
    A2 = (g.random(n) < expit(a + 0.6 * L)).astype(int)
    return pd.DataFrame(
        dict(S=S, W=W, A1=A1, L2=L, A2=A2, Y=(g.random(n) < py(S, W, A1, L, A2)).astype(int))
    )


def design(label, h, w):
    return np.column_stack([np.ones(len(w)), np.full(len(w), float(str(label) == "always"))])


def weighted(engine, folds, project=True, bound=0.12, clusters=60, **extra):
    rng = np.random.default_rng(83)
    d = law(6000, rng)
    d["w"] = rng.uniform(0.3, 1.7, len(d))
    d.loc[::17, "w"] = 0
    d["id"] = np.arange(len(d)) % clusters
    opts = dict(
        outcome_learner=C(),
        treatment_learner=C(),
        pseudo_learner=R(),
        n_folds=folds,
        simultaneous=False,
        g_bounds=(bound, 1.0),
        random_state=1,
    )
    kw = dict(
        treatment=["A1", "A2"],
        baseline=["S", "W"],
        time_varying=[[], ["L2"]],
        outcome="Y",
        weights="w",
        id="id",
    )
    model = (
        dict(msm=MSM(design=design, terms=("1", "diff"), design_kind="known"), reference=None)
        if project
        else dict(reference="never")
    )
    return engine(P, **model, **(opts | extra)).fit(d, **kw)


def censored(c=-1, b=None, bound=0.35, n=12000):
    g = np.random.default_rng([3389, 0])
    W = g.integers(-1, 2, n)
    A1 = (g.random(n) < 0.5).astype(int)
    C1 = (g.random(n) < expit(c + W)).astype(float)
    L = (g.random(n) < pl(W, A1)).astype(float)
    A2 = (g.random(n) < (0.5 if b is None else expit(b + 0.8 * W))).astype(int)
    Y = (g.random(n) < expit(-0.5 + 0.5 * W + 0.4 * A1 + 0.5 * A2 + 0.6 * L + 0.6 * A2 * W)).astype(
        float
    )
    m = C1 == 0
    d = pd.DataFrame(
        dict(
            W=W,
            A1=A1,
            C1=C1,
            L2=np.where(m, np.nan, L),
            A2=np.where(m, np.nan, A2),
            C2=np.where(m, np.nan, 1.0),
            Y=np.where(m, np.nan, Y),
        )
    )
    return BlipProjection(
        features={2: ["W"]},
        g_bounds=(bound, 1.0),
        n_folds=2,
        outcome_learner=C(),
        pseudo_learner=R(),
        treatment_learner=C(),
        simultaneous=False,
        random_state=1,
    ).fit(
        d,
        outcome="Y",
        treatment=["A1", "A2"],
        censoring=["C1", "C2"],
        baseline=["W"],
        time_varying=[[], ["L2"]],
    )


def strat(label, h, w):
    s = np.asarray(w.S, float)
    t = float(str(label) == "always")
    return np.column_stack([1 - s, s, t * (1 - s), t * s])


def mixed():
    d = law(16000, np.random.default_rng([3389, 0]))
    return LTMLE(
        P,
        reference=None,
        msm=MSM(design=strat, terms=("S0", "S1", "always:S0", "always:S1"), design_kind="known"),
        n_folds=1,
        g_bounds=(0.08, 1.0),
        outcome_learner=C(),
        pseudo_learner=R(),
        treatment_learner=C(),
        simultaneous=True,
        random_state=1,
    ).fit(d, treatment=["A1", "A2"], baseline=["S", "W"], time_varying=[[], ["L2"]], outcome="Y")


def fits():
    for engine, k in [(LTMLE, 1), (LTMLE, 2), (SDR, 2)]:
        for b in (0.12, 1e-6):
            for projected in (True, False):
                yield f"{engine.__name__}.{k}.{b}.{projected}", weighted(engine, k, projected, b)
    from tests.unit import test_replicate_projection_fits as rep

    for route in ("IPSI", "blip", "LTMLE", "hazard", "SDR"):
        yield "rep." + route, rep.ROUTES[route](rep.THIN)
    yield "repeats", weighted(LTMLE, 2, repeats=3)
    yield "strata", mixed()
    for c, b in [(1.5, -1), (-1, None)]:
        yield f"blip{c}", censored(c, b)
    yield "exact", blip.fit(blip.laws.law_p())
    for model in (None, policy._trend()):
        yield (
            f"policy.{model is None}",
            policy._fit(policy.law.frame(), model, **policy._exact(g_bounds=(0.35, 1.0))),
        )
    for link in ("identity", "log", "logit"):
        for law in (hazard.LAW, hazard.COMPETING):
            yield (
                f"hazard.{link}.{law is hazard.LAW}",
                hazard._fit(law, hazard._msm(link=link, weighted=True)),
            )


def record(name, f):
    for k, e in f.estimates.items():
        yield (
            name + "/" + k,
            dict(
                psi=float(e.psi).hex(),
                curve=hashlib.sha256(np.asarray(e.influence_curve).tobytes()).hexdigest(),
                spread=float(e.plugin_std_error).hex(),
                ci=[float(i).hex() for i in e.plugin_interval],
                status=e.inference,
                label=e.support.label,
                public=e.supplies_inference,
                R=e.bound_ratio,
                H=e.omission_reach,
            ),
        )
    if hasattr(f, "node_fits"):
        for j, inner in enumerate(f.node_fits):
            yield from record(name + f".inner{j + 1}", inner)
    if getattr(f, "n_repeats", 1) > 1:
        for i, d in enumerate(f.repeats):
            yield from record(name + f".draw{i}", d)


if __name__ == "__main__":
    output = {}
    for name, f in fits():
        output.update(record(name, f))
        Path(sys.argv[1]).write_text(json.dumps(output, indent=1), newline="\n")
    print(len(output), "rows")
    if len(sys.argv) > 2:
        before = json.loads(Path(sys.argv[2]).read_text())
        assert output.keys() == before.keys()
        for name, v in output.items():
            old = before[name]
            hit = v["R"] is not None and v["R"] < 0.95 and v["H"] >= 0.65
            for key in ("psi", "curve", "spread", "ci") + (
                () if hit else ("status", "label", "public")
            ):
                if old[key] != v[key]:
                    print("MOVED", name, key, old[key], v[key])
            if old["public"] and not v["public"]:
                print("LOST", name, v["R"], v["H"])
