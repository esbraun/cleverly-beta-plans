"""B6 public display replay at e42b72b. Fixed data, no coverage inference."""
import json
import os

for name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"
os.environ["MPLBACKEND"] = "Agg"

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import cleverly as c
import cleverly.plotting as plots
from cleverly.dose_response import DoseResponse

seed = 61871
g = np.random.default_rng(seed)
w = g.integers(2, size=4000)
a = g.uniform(0, 5, len(w))
y = g.binomial(1, 1 / (1 + np.exp(1 - 0.3 * a - 0.4 * w)))
data = pd.DataFrame(dict(w=w, a=a, y=y))
design = c.PointTreatment(outcome="y", treatment="a", adjustment=("w",),
                          treatment_kind="continuous")


def check(n, draws, kernel="epanechnikov"):
    curve = DoseResponse(doses=[1., 2.5, 4.], bandwidths=[.8, 1.2],
                         support=(.5, 4.5), kernel=kernel)
    result = c.CausalStudy(data.iloc[:n], design=design).identify(c.DoseResponseCurve(curve)).estimate(
        outcome_learner=LogisticRegression(max_iter=500),
        treatment_learner=LogisticRegression(max_iter=500), density_bins=10,
        n_folds=5, n_multiplier=draws, random_state=seed, n_jobs=1)
    table = result.to_frame()
    support = result.band.support
    record = dict(n=n, draws=draws, kernel=kernel, low=int(table.low_support.sum()),
                  points=sorted({e.support.label for e in result.estimates.values()}),
                  band=support.label, reason=support.reason, limits=support.limits,
                  summary_experimental="experimental" in str(result.summary()).lower(),
                  columns=list(table), exported_labels=sorted(set(table.support)),
                  exported_band_matches=bool(np.allclose(
                      table[["band_lower", "band_upper"]],
                      [result.band.bands[key] for key in table.estimand])),
                  expected="Identify the band's own status with its bounds. Flag experimental "
                           "bands in plot notes. Distinguish hidden bands from drawn intervals.")
    for mode in (None, "none"):
        fig = plots.curve(result, band=mode)
        fig.canvas.draw()
        record["default" if mode is None else "hidden"] = dict(
            legend=fig.axes[0].get_legend_handles_labels()[1], notes=plots.notes(fig))
        plt.close(fig)
    print(json.dumps(record), flush=True)
    return table


reference = check(4000, 10_000)
reduced = check(4000, 2000)
cols = ["psi", "ci_lower", "ci_upper", "support"]
print(json.dumps(dict(expected="same point values and labels, different band",
                      same_points=reference[cols].equals(reduced[cols]),
                      same_band=reference.band_lower.equals(reduced.band_lower))))
check(4000, 10_000, "triweight")  # Planted experimental point labels as well.
check(800, 10_000)  # Below the smallest registered n, independent of reduced draws.
