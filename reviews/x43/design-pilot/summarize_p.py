"""Summarize the X43 family-P pilot: per (config, n, estimand) the design-test statistics.

Columns: replicates, standardized bias (mean error / SD of estimate), SE ratio (mean SE / SD),
relative SD of the SE, coverage, rejection rate (|est/SE| > 1.96), sqrt(n) * SD, median movement,
mean fit seconds.
"""
import sys
import numpy as np, pandas as pd
rows = pd.read_csv(sys.argv[1])
out = []
for (config, n, name), g in rows.groupby(["config", "n", "estimand"]):
    err = g.estimate - g.truth
    sd = g.estimate.std(ddof=1)
    out.append(dict(config=config, n=n, estimand=name, replicates=len(g),
                    standardized_bias=err.mean() / sd, se_ratio=g.std_error.mean() / sd,
                    se_noise=g.std_error.std(ddof=1) / g.std_error.mean(),
                    coverage=g.covered.mean(), rejected=(np.abs(g.estimate / g.std_error) > 1.959964).mean(),
                    root_n_sd=np.sqrt(n) * sd,
                    movement=g["movement"].median() if "movement" in g else np.nan,
                    seconds=g.seconds.mean()))
table = pd.DataFrame(out)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500)
print(table.round(4).to_string(index=False))
table.to_csv(sys.argv[2], index=False)
