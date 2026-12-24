"""Paired SE ratio of a re-run study over its committed draws, replicate by replicate.

Usage, in a cleverly-tmle checkout: python paired_se.py <directory> <file stem> [base ref]
"""

import io
import subprocess
import sys

import pandas as pd

study, stem = sys.argv[1:3]
base = sys.argv[3] if len(sys.argv) > 3 else "4940e26bc9"


def read(ref: str) -> pd.DataFrame:
    path = f"tests/canonical/{study}/{stem}.parquet"
    return pd.read_parquet(io.BytesIO(subprocess.check_output(["git", "show", f"{ref}:{path}"])))


old, new = read(base), read(f"origin/claude/x151-rerun-{study}")
keys = [k for k in ("implementation", "scenario", "estimand", "property", "cell") if k in old]
assert old[[*keys, "replicate"]].equals(new[[*keys, "replicate"]])
estimate = "inference_estimate" if "inference_estimate" in old else "estimate"
rows = []
for cell, before in old.groupby(keys):
    after = new.loc[before.index]
    ratio = after.std_error / before.std_error
    sd = before[estimate].std()
    rows.append(
        {
            "cell": "/".join(cell),
            "max_dpsi": (before.estimate - after.estimate).abs().max(),
            "before": before.std_error.mean() / sd,
            "after": after.std_error.mean() / after[estimate].std(),
            "ratio_mean": ratio.mean(),
            "ratio_median": ratio.median(),
            "ratio_q99": ratio.quantile(0.99),
            "share_up": (ratio > 1.0001).mean(),
            "coverage": after.covered.mean(),
        }
    )
print(pd.DataFrame(rows).round(4).to_string(index=False))
