"""X328: one line per fit, target and strength from the raw files of the drift scripts.

python summarize.py RAW_DIR [NAME] writes NAME (drift.csv by default) beside this file. `drift_sd` is the mean of the drift
in standard errors, `drift_error` its Monte Carlo error, `coverage` that of the package's limit or
interval at .95, `licensed` the share of draws whose registry reading is licensed. `signal` is the
number of covariates in the law of the bound probe (SIGNAL in ovb_drift.py). It is blank elsewhere.
`draws` counts every seed. The upper-end drift of the optimal rule at n = 2,000 with 2 covariates
comes from 1,050 of its 1,684, because the first runs did not record it.
"""

import sys
from pathlib import Path

import pandas as pd

KEYS = ["study", "fit", "learner", "overlap", "signal", "n", "p", "target", "setting", "end"]
parts = []
for path in sorted(Path(sys.argv[1]).glob("*.csv")):
    raw = pd.read_csv(path)
    if "strength" in raw:
        raw = raw[raw.level != 0.975].assign(study="ovb", target=raw.estimand)
        raw["setting"] = "multiplier " + raw.strength.astype(str)
        raw["signal"] = raw["signal"] if "signal" in raw else 4
    elif "gamma" in raw:
        raw = raw.assign(study="tilt", target="ey1", overlap="study law", end="two-sided")
        raw["fit"] = raw.folds.map({0: "in sample", 10: "10 folds"})
        raw["setting"] = "gamma " + raw.gamma.astype(str)
    elif "ci_covers" in raw:
        base = raw.assign(study="optimal rule", fit="10 folds, known g", target="ey_optimal_rule",
                          overlap="study law")
        point = base.assign(setting="estimate", end="two-sided", covered=raw.ci_covers, licensed=None)
        ends = [
            base.assign(setting=f"multiplier {value}", end="upper",
                        drift=raw.get(f"updrift_{name}", float("nan")),
                        covered=raw[f"covered_upper_{name}_0.95"], licensed=raw[f"licensed_{name}_0.95"])
            for name, value in (("default", 0.0305), ("measured", 0.2739))
        ]
        raw = pd.concat([point, *ends])
    else:
        continue
    pairs = raw["pairs"].fillna(False) if "pairs" in raw else False
    raw["learner"] = pd.Series(pairs, index=raw.index).map({True: "pairwise products", False: "main terms"})
    parts.append(raw)
data = pd.concat(parts, ignore_index=True)
data["signal"] = data["signal"].astype("Int64")
data["z"] = data.drift / data["sd"]
data["licensed"] = data.licensed.map(lambda v: None if pd.isna(v) else float(str(v) == "True"))
data["supported"] = (data.status == "supported").astype(float)
table = data.groupby(KEYS, dropna=False).agg(
    draws=("seed", "nunique"), drift_sd=("z", "mean"), drift_error=("z", "sem"),
    coverage=("covered", "mean"), supported=("supported", "mean"), licensed=("licensed", "mean"),
).reset_index()
table.insert(7, "p2_per_n", table.p**2 / table.n)
table.round(4).to_csv(Path(__file__).with_name(sys.argv[2] if len(sys.argv) > 2 else "drift.csv"), index=False)
print(len(table), "lines")

pit = []
for path in sorted(Path(sys.argv[1]).glob("pit-*.csv")):
    raw = pd.read_csv(path)
    for curve in ("survival", "censoring"):
        ratio = raw[f"{curve}_statistic"] / raw[f"{curve}_df"]
        pit.append(dict(
            law=raw.law[0], n=raw.n[0], p=raw.p[0], curve=curve, draws=len(raw),
            global_rejects=(raw[f"{curve}_p"] < 0.05).mean(), statistic_per_df=ratio.mean(),
            statistic_error=ratio.sem(), local_rejects=(raw[f"{curve}_local_p"] < 0.05).mean(),
        ))
if pit:
    pd.DataFrame(pit).round(4).to_csv(Path(__file__).with_name("pit.csv"), index=False)
