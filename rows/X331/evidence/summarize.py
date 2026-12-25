"""python summarize.py RAW_DIR: one line per fit from the raw files of regret_pilot.py, in regret.csv.

A draw that two runs share counts once. `covers_true_regret` extends the interval by the true regret of
the draw's fold rules in place of its estimate.
"""

import sys
from pathlib import Path

import pandas as pd

KEYS = ["law", "learner", "folds", "n", "p"]
raw = pd.concat([pd.read_csv(path) for path in sorted(Path(sys.argv[1]).glob("[a-z]-*.csv"))])
raw = raw.drop_duplicates([*KEYS, "seed"])
raw["with_truth"] = (raw.z_optimal > -1.96 - raw.z_regret) & (raw.z_optimal < 1.96)
table = raw.groupby(KEYS).agg(
    draws=("seed", "size"), regret=("z_regret", "mean"), estimated=("z_hat", "mean"),
    estimated_sd=("z_hat", "std"), bias=("z_optimal", "mean"), sd=("z_optimal", "std"),
    sd_learned=("z_learned", "std"), covers=("covers_optimal", "mean"),
    covers_learned=("covers_learned", "mean"), covers_shifted=("covers_shifted", "mean"),
    covers_extended=("covers_extended", "mean"), covers_true_regret=("with_truth", "mean"),
    upper=("covers_upper", "mean"), upper_extended=("covers_upper_ext", "mean"),
)
table.round(4).reset_index().to_csv(Path(__file__).with_name("regret.csv"), index=False)
