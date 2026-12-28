"""The cost law of the independent review and its relatives: four cells, one with a rare large cost.

Usage: python net_cost.py FITS [LAW ...], with src of a cleverly-tmle checkout on PYTHONPATH and BEFORE set (net_before.py).
"""

import os
import sys
import warnings
from dataclasses import dataclass

os.environ["OPENBLAS_NUM_THREADS"] = os.environ["OMP_NUM_THREADS"] = "1"

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from net_variants import MODES, read
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LinearRegression

from cleverly.bases import Linear, Modifiers
from cleverly.data import CausalData
from cleverly.effect_modification import EffectModification
from cleverly.estimators import TMLE


@dataclass(frozen=True)
class Law:
    """``rows`` a cell, a cost of ``mean / chance`` with probability ``chance`` in the treated group."""

    rows: int
    chance: float
    spread: float = 0.1 / np.sqrt(3)  # SD of the other costs over their mean
    noise: str = "uniform"
    level: float = 0.0  # added to the untreated costs where W = 1
    slope: float = 0.0  # of the other costs in X
    mean: float = 0.1
    random: bool = False
    wide: float = 1.0  # noise of the untreated outside the group, over that of the others
    pays: float = 0.0  # a payment of this size in place of the large one


LAWS = {
    "review": Law(150, 1 / 150),
    "random_cells": Law(150, 1 / 150, random=True),
    "chance_02": Law(150, 0.02),
    "spread_20": Law(150, 1 / 150, 0.2),
    "spread_50": Law(150, 1 / 150, 0.5),
    "spread_100": Law(150, 1 / 150, 1.0, "exponential"),
    "two_levels": Law(150, 1 / 150, level=0.4),
    "covariate": Law(150, 1 / 150, 0.1 / np.sqrt(3) / 4, slope=0.05, mean=0.4),
    "review_24": Law(24, 1 / 24),
    "spread_50_24": Law(24, 1 / 24, 0.5),
    "two_levels_24": Law(24, 1 / 24, level=0.4),
    "covariate_24": Law(24, 1 / 24, 0.1 / np.sqrt(3) / 4, slope=0.05, mean=0.4),
    "wide_2": Law(150, 1 / 150, wide=2.0),
    "wide_4": Law(150, 1 / 150, wide=4.0),
    "wide_6": Law(150, 1 / 150, wide=6.0),
    "wide_9": Law(150, 1 / 150, wide=9.0),
    "wide_4_60": Law(60, 1 / 60, wide=4.0),
    "wide_6_24": Law(24, 1 / 24, wide=6.0),
    "wide_6_levels": Law(150, 1 / 150, wide=6.0, level=0.4),
    "pays_150": Law(150, 0.005, pays=0.01),
    "pays_60": Law(60, 0.005, pays=0.01),
    "pays_24": Law(24, 0.005, pays=0.01),
    "structural": Law(150, 0.0),
    "structural_24": Law(24, 0.0),
}


def draw(law, seed):
    """One sample, and whether the treated group has a cost."""
    rng = np.random.default_rng([99, seed])
    n = 4 * law.rows
    index = np.arange(n)
    v, a = (index < 2 * law.rows).astype(float), (index % 2).astype(float)
    if law.random:
        v, a = rng.integers(0, 2, n).astype(float), rng.integers(0, 2, n).astype(float)
    x, w = rng.normal(size=n), (index // 2 % 2).astype(float)
    half = law.mean * law.spread * np.sqrt(3)
    y = law.mean + rng.uniform(-half, half, n) * np.where((v == 0) & (a == 0), law.wide, 1.0)
    if law.noise == "exponential":
        y = rng.exponential(law.mean, n)
    y = y + law.level * w * (a == 0) + law.slope * x
    cell = (v == 1) & (a == 1)
    hit = cell & (rng.uniform(size=n) < law.chance)
    y[cell] = 0.0
    if hit.any():
        y[hit] = law.pays or law.mean / law.chance
    return pd.DataFrame({"V": v, "W": w, "X": x, "A": a, "Y": y}), bool(hit.any())


def one(name, seed):
    warnings.simplefilter("ignore")
    law = LAWS[name]
    data, hit = draw(law, seed)
    terms = ["V", "W"] if law.level else ["V"]
    top = law.mean / law.chance if law.chance else 1.0
    fit = TMLE(
        outcome_learner=LinearRegression(),
        outcome_by_arm=True,
        treatment_learner=DummyClassifier(),
        cross_fit=False,
        random_state=0,
        simultaneous=False,
        q_bounds=(min(0.0, data["Y"].min()), max(top, data["Y"].max())),
        effect_modification=EffectModification(Linear(terms), Modifiers(terms), "difference"),
    )
    container = CausalData.from_frame(data, outcome="Y", treatment="A", covariates=["V", "W", "X"])
    estimate = list(fit.fit(container).single().estimates.values())[1]
    low, high = estimate.plugin_interval
    truth = law.pays * law.chance - law.mean if law.pays or not law.chance else 0.0
    return {"hit": hit, "covered": low <= truth <= high, "status": estimate.inference} | read(estimate)


if __name__ == "__main__":
    for name in sys.argv[2:] or LAWS:
        rows = pd.DataFrame(Parallel(4)(delayed(one)(name, seed) for seed in range(int(sys.argv[1]))))
        silent = ~rows["hit"]
        print(f"\n{name}: silent {silent.sum()} of {len(rows)}, main covers {rows['covered'].mean():.3f}")
        print("  status of the silent:", rows.loc[silent, "status"].value_counts().to_dict())
        for mode in MODES:
            shown = rows[mode] <= 0.1
            print(
                f"  {mode:3} silent and shown {(shown & silent).sum()}, others withheld"
                f" {(~shown & ~silent).sum()}, shown cover {rows['covered'][shown].mean():.3f},"
                f" share of the silent {rows[mode][silent].quantile([0.05, 0.5, 0.95]).round(3).tolist()}"
            )
