"""Decisions of the netting on two-horizon survival fits, with the squares of one horizon or the mean of both.

    BEFORE=<_silent_outcomes.py of 6ad822cd> python net_horizons.py [samples]

Run it from the root of a cleverly-tmle checkout with the patched rule, with ``.`` and ``src`` on the path.

before   the rule of 6ad822cd
patched  the rule of the checkout, where the level is the mean of the squares of the rows
own      the same, and the first node holds the squares of the horizon that the contrast reads
"""

import sys
import warnings
from dataclasses import replace

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from net_before import rule as before

import cleverly.inference._silent_outcomes as patched
import cleverly.longitudinal.msm as msm
from tests.unit import test_silent_outcome_routes as routes

LAWS = {
    "no first event among the treated of a group of 192": (96, (0.3, 0.2), True),
    "a group of 48 with a lower risk": (24, (0.08, 0.2), False),
    "a group of 120 with a lower risk": (60, (0.05, 0.2), False),
    "a group of 80 with the risk of the others": (40, (0.05, 0.05), False),
}


def design(label, horizon, data):
    terms = routes.by_regimen(label, horizon, data)
    terms = np.column_stack([terms, terms[:, 1] * terms[:, 2]])
    return np.column_stack([terms * (horizon == t) for t in (1, 2)])


MODEL = routes.MSM(
    design=design,
    terms=("c1", "d1", "v1", "dv1", "c2", "d2", "v2", "dv2"),
    design_kind="known",
    link="identity",
)


def draw(size, risk, silent, seed):
    data = routes.frame(size, events=True, seed=seed)
    rng = np.random.default_rng([7, seed])
    chance = np.where(data["V"] == 1, *risk)
    first, second = (rng.uniform(size=len(data)) < chance for _ in range(2))
    if silent:
        first &= data["V"] + data["A1"] != 2
    data["S1"] = first.astype(float)
    data["S2"] = np.where(first, np.nan, second)
    data["B2"] = np.where(first, np.nan, data["A2"])
    return data


def one(law, seed):
    warnings.simplefilter("ignore")
    squares, original = {}, msm.outcome_rows

    def capture(data, model, fits, scaler):
        residuals = [
            np.where(
                f.scored_nodes[0].trained_on & (f.scored_nodes[0].clever != 0),
                f.steps[0].pseudo_outcome - f.steps[0].targeted,
                np.nan,
            )
            for f in fits
        ]
        for horizon in (1, 2):
            own = [r for r, f in zip(residuals, fits, strict=True) if f.horizon == horizon]
            squares[horizon] = np.nanmean(np.square(own), axis=0)
        return original(data, model, fits, scaler)

    msm.outcome_rows = capture
    try:
        fit = routes.sequential(
            draw(*LAWS[law], seed),
            leading={"never": 0, "always": 1, "early": [1, 0]},
            columns=routes.SURVIVAL,
            horizons=[1, 2],
            msm=MODEL,
        )
    finally:
        msm.outcome_rows = original
    part = next(iter(fit.estimates.values())).deciding[0].design
    first, last = part.outcomes
    rng = np.random.default_rng(seed)
    contrasts = [np.r_[rng.normal(size=4) * (k % 2 == 0), rng.normal(size=4) * (k % 2)] for k in range(40)]
    out = []
    for kind, combination in [("coefficient", row) for row in np.eye(8)] + [
        ("contrast", c) for c in contrasts
    ]:
        horizon = 2 if combination[4:].any() else 1
        reported = combination @ part.variance @ combination * part.rows.count**2
        found = {
            "before": before.silent_variances([first, last], combination)[0],
            "patched": patched.silent_variances([first, last], combination)[0],
            "own": patched.silent_variances([replace(first, squares=squares[horizon]), last], combination)[0],
        }
        shares = {key: s / (s + reported) if s + reported > 0 else 0.0 for key, s in found.items()}
        out.append({"law": law, "kind": kind} | shares)
    return out


if __name__ == "__main__":
    samples = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    fits = Parallel(4)(delayed(one)(law, seed) for law in LAWS for seed in range(samples))
    rows = pd.DataFrame([row for fit in fits for row in fit])
    held = rows[["before", "patched", "own"]] > 0.1
    rows["patch_moves"], rows["horizon_moves"] = (
        held["before"] != held["patched"],
        held["patched"] != held["own"],
    )
    rows["distance"] = (rows["own"] - rows["patched"]).abs()
    print(
        rows.groupby(["law", "kind"])
        .agg(
            read=("own", "size"),
            patch_moves=("patch_moves", "sum"),
            horizon_moves=("horizon_moves", "sum"),
            largest=("distance", "max"),
        )
        .to_string()
    )
