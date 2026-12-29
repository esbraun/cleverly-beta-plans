"""DRTMLE at 10 clusters with settings the study does not run: python settings.py DRAWS"""

import warnings

warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
from joblib import Parallel, delayed
from tests.studies import few_cluster_point_estimands as s, few_cluster_floor_tmle as src

L, J = "unequal_share", 10
C = {
    "default": {},
    "guard_Q": {"guard": ("Q",)},
    "no_guard": {"guard": ()},
    "folds3": {"n_folds": 3},
    "bounds05": {"g_bounds": (0.05, 0.95)},
}
spec = s.law(L)
opt = s.OPTIONS["plain"]
tr = None


def one(i):
    f = s.draw(L, J, "plain", s.draw_seed(L, "plain", J, i, "property"))
    f, _ = s.positivity_frame((L, "plain", J), i, "property", f)
    ov = opt.overrides(spec, "drtmle_known")
    ro = {} if opt.roles is None else opt.roles(spec, "drtmle_known")
    o = {}
    for n, c in C.items():
        try:
            e = src.point_result(
                "drtmle_known", f, J, covariate_columns=spec.covariates, roles=ro, **{**ov, **c}
            ).estimates["ate"]
            o[n] = (
                e.psi,
                e.std_error,
                e.reference_df,
                e.ci()[0] if callable(e.ci) else e.ci[0],
                e.ci()[1] if callable(e.ci) else e.ci[1],
            )
        except Exception as x:
            o[n] = type(x).__name__
    return o



b = pd.read_parquet(
    s.STUDY.artifacts / "property-audit-rows.parquet",
    filters=[("estimate_cell", "==", "drtmle_known-plain-ate__unequal_share__j10")],
)
t = b.truth.iloc[0]
import sys

N = int(sys.argv[1])
R = Parallel(n_jobs=4)(delayed(one)(i) for i in range(N))
for n in C:
    v = [r[n] for r in R if not isinstance(r[n], str)]
    x = np.array(v, float)
    h = (x[:, 3] <= t) & (t <= x[:, 4])
    k = h.sum()
    print(
        n,
        len(v),
        "lost",
        pd.Series([r[n] for r in R if isinstance(r[n], str)]).value_counts().to_dict(),
        "cov",
        round(k / N, 4),
        "mcse",
        round((k / N * (1 - k / N) / N) ** 0.5, 4),
        "sd",
        x[:, 0].std().round(4),
        "meanse",
        x[:, 1].mean().round(4),
        "bias",
        (x[:, 0] - t).mean().round(4),
    )
