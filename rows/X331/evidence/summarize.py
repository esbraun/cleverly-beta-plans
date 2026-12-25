"""python summarize.py RAW_DIR: one line per fit from the raw files of regret_pilot.py, in regret.csv, and
the same intervals among the fits that the label would call supported, in labelled.csv.
`labelled_30` and `labelled_40` are the share labelled at a limit of .30 or .40 on U in place of .35, and
`labelled_misses` is the share of all fits that are labelled and miss.

A draw that two runs share counts once. `covers_true_regret` extends the interval by the true regret of
the draw's fold rules in place of its estimate.
"""

import sys
from pathlib import Path

import pandas as pd

KEYS = ["law", "learner", "folds", "n", "p"]
raw = pd.concat([pd.read_csv(path) for path in sorted(Path(sys.argv[1]).glob("*.csv"))])
raw = raw.sort_values("unsettled", na_position="last").drop_duplicates([*KEYS, "seed"])
raw["with_truth"] = (raw.z_optimal > -1.96 - raw.z_regret) & (raw.z_optimal < 1.96)
table = raw.groupby(KEYS).agg(
    draws=("seed", "size"), regret=("z_regret", "mean"), estimated=("z_hat", "mean"),
    estimated_sd=("z_hat", "std"), upper_bound=("z_sup", "mean"), bias=("z_optimal", "mean"), sd=("z_optimal", "std"),
    sd_learned=("z_learned", "std"), covers=("covers_optimal", "mean"),
    covers_learned=("covers_learned", "mean"), covers_shifted=("covers_shifted", "mean"),
    covers_extended=("covers_extended", "mean"), covers_true_regret=("with_truth", "mean"),
    upper=("covers_upper", "mean"), upper_extended=("covers_upper_ext", "mean"),
    covers_bound=("covers_sup", "mean"), unsettled=("unsettled", "mean"), below_misses=("below_misses", "mean"),
    no_one=("contrast0_covers", "mean"), no_one_extended=("contrast0_extended", "mean"),
    everyone=("contrast1_covers", "mean"), everyone_extended=("contrast1_extended", "mean"),
)
table.round(4).reset_index().to_csv(Path(__file__).with_name("regret.csv"), index=False)

rows = []
for key, part in raw.dropna(subset="unsettled").groupby(KEYS):
    ends = {"value": ("z_hat", "covers_extended"), "less no one": ("contrast0_hat", "contrast0_extended"),
            "less everyone": ("contrast1_hat", "contrast1_extended")}
    for target, (allowance, covers) in ends.items():
        inside = (part.unsettled <= 0.35) & (part[allowance] <= 0.8)
        rows.append(dict(zip(KEYS, key)) | dict(target=target, draws=len(part), labelled=inside.mean(),
                    labelled_draws=inside.sum(), covers_all=part[covers].mean(),
                    covers=part[covers][inside].mean(), covers_outside=part[covers][~inside].mean(),
                    labelled_misses=(inside & (part[covers] == 0)).mean(),
                    labelled_30=((part.unsettled <= 0.30) & (part[allowance] <= 0.8)).mean(),
                    labelled_40=((part.unsettled <= 0.40) & (part[allowance] <= 0.8)).mean()))
pd.DataFrame(rows).round(4).to_csv(Path(__file__).with_name("labelled.csv"), index=False)
