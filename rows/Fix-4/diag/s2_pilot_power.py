"""Fix-4 S2 pilot pass probabilities at R = 4,000 (plan 5.2), from the 400-draw pilot rows.

Each outer draw resamples 4,000 of a cell's 400 pilot fits with replacement (whole fits, so the
positive and IID-control arms of one fit stay paired and the SE tail is kept), then applies the
study's own rules with the study's margins and 10,000 inner bootstrap replicates:

* positive: exact 99% coverage lower bound >= 0.90 and the bias equivalent within 0.25 SD;
* clause 1: paired IID/cluster SE ratio 99% upper endpoint < 0.80;
* clause 2: the positive arm's SE-ratio 99% upper endpoint <= 1.20.

    PYTHONPATH=<cleverly-tmle> python s2_pilot_power.py PILOT_DIR OUTER sizes:J [...]
"""

import json
import sys
import zlib

import numpy as np
import pandas as pd

from tests.studies.clustered_few_cluster_tmle import STUDY
from tests.studies.evidence.properties import (
    paired_se_ratio_interval,
    se_ratio_interval,
    summarize_cells,
)
from tests.studies.evidence.property_verdicts import FEW_CLUSTER_IID_CONTROL_CEILING

R = 4_000
margins = STUDY.margins
folder, outer = sys.argv[1], int(sys.argv[2])
for spec in sys.argv[3:]:
    sizes, clusters = spec.split(":")
    rows = pd.read_parquet(f"{folder}/{sizes}_J{clusters}.parquet")
    positive_cell = f"drtmle_crossfit__{sizes}__j{clusters}__t_reference"
    control_cell = f"drtmle_crossfit__{sizes}__j{clusters}__iid_t_control"
    pos = rows[rows["cell"] == positive_cell].sort_values("replicate").reset_index(drop=True)
    ctl = rows[rows["cell"] == control_cell].sort_values("replicate").reset_index(drop=True)
    assert (pos["replicate"].to_numpy() == ctl["replicate"].to_numpy()).all()
    draws = len(pos)

    def stats(p: pd.DataFrame, c: pd.DataFrame, seed: int) -> dict[str, float]:
        both = pd.concat([p, c], ignore_index=True)
        summary = summarize_cells(
            both,
            margin=margins.standardized_bias,
            confidence_level=margins.confidence_level,
            alpha=margins.alpha,
        ).set_index("cell")
        ratio = se_ratio_interval(
            p,
            replicates=margins.bootstrap_replicates,
            confidence_level=margins.confidence_level,
            seed=seed,
        )
        paired = paired_se_ratio_interval(
            c,
            p,
            replicates=margins.bootstrap_replicates,
            confidence_level=margins.confidence_level,
            seed=seed + 1,
        )
        row = summary.loc[positive_cell]
        return {
            "coverage": float(row["coverage"]),
            "coverage_ci_lower": float(row["coverage_ci_lower"]),
            "bias_equivalent": bool(row["bias_equivalent"]),
            "standardized_bias": float(row["standardized_bias"]),
            "se_ratio": float(row["se_ratio"]),
            "se_ratio_ci_upper": float(ratio.high),
            "paired": float(paired.ratio),
            "paired_ci_upper": float(paired.interval.high),
        }

    # The pilot itself, read at its own size.
    pilot = stats(pos, ctl, 1)
    se = pos["std_error"].to_numpy()
    pilot["max_se_over_emp_sd"] = float(se.max() / pos["estimate"].std(ddof=1))
    rng = np.random.default_rng(zlib.crc32(f"pilot-power/{spec}".encode()))
    flags = []
    for b in range(outer):
        index = rng.integers(0, draws, R)
        p = pos.iloc[index].assign(replicate=np.arange(R), requested_replicates=R)
        c = ctl.iloc[index].assign(replicate=np.arange(R), requested_replicates=R)
        s = stats(p.reset_index(drop=True), c.reset_index(drop=True), 1000 + 2 * b)
        flags.append(
            {
                "positive": s["coverage_ci_lower"] >= margins.coverage_floor
                and s["bias_equivalent"],
                "clause1": s["paired_ci_upper"] < FEW_CLUSTER_IID_CONTROL_CEILING,
                "clause2": s["se_ratio_ci_upper"] <= margins.se_ratio_sanity[1],
                "se_ratio_ci_upper": s["se_ratio_ci_upper"],
                "paired_ci_upper": s["paired_ci_upper"],
            }
        )
        if b % 50 == 49:
            done = pd.DataFrame(flags)
            print(
                spec,
                b + 1,
                "positive",
                round(float(done["positive"].mean()), 4),
                "clause1",
                round(float(done["clause1"].mean()), 4),
                "clause2",
                round(float(done["clause2"].mean()), 4),
                flush=True,
            )
    frame = pd.DataFrame(flags)
    result = {
        "cell": spec,
        "draws": draws,
        "outer": outer,
        "pilot": pilot,
        "pass_positive": float(frame["positive"].mean()),
        "pass_clause1": float(frame["clause1"].mean()),
        "pass_clause2": float(frame["clause2"].mean()),
        "pass_control": float((frame["clause1"] & frame["clause2"]).mean()),
        "se_ratio_ci_upper_q": frame["se_ratio_ci_upper"].quantile([0.5, 0.9, 0.99]).tolist(),
        "paired_ci_upper_q": frame["paired_ci_upper"].quantile([0.5, 0.9, 0.99]).tolist(),
    }
    with open(f"{folder}/power_{sizes}_J{clusters}.json", "w") as handle:
        json.dump(result, handle, indent=1)
    print(json.dumps(result), flush=True)
