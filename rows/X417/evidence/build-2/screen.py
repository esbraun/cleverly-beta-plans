"""Generate the 21 designs, compare support digests and fit the first order per weight."""

import numpy as np


rng = np.random.default_rng(741701)

n = 480
v = rng.normal(size=n)


def cases():
    for counts in ([320, 160], [474, 6], [460, 12, 5, 3]):
        groups = np.repeat(np.arange(len(counts)), counts)
        indicators = np.eye(len(counts))[groups, 1:].astype("f")
        z = (indicators - indicators.mean(0)) / indicators.std(0)
        for label, x in [
            ("center", v),
            ("year", rng.integers(1990, 2026, n)),
            ("log2", np.exp(v * 2)),
            ("log4", np.exp(v * 4)),
        ]:
            x = x.astype("f")[:, None]
            yield label + str(counts), np.c_[np.ones(n), z, x, z * x]
        yield "dummies" + str(counts), np.c_[np.ones(n), indicators]
        for dx in (1e-4, 1e-6):
            yield (
                "copies" + str(dx) + str(counts),
                np.c_[np.ones(n), v, v[:, None] + dx * indicators.astype(float)],
            )


import hashlib, json, warnings
from cleverly._model_scope import _row_support
from cleverly.longitudinal import LTMLE
from cleverly.msm import MSM
from sklearn.linear_model import LinearRegression, LogisticRegression
import pandas as pd

warnings.simplefilter("ignore")
for name, x in cases():
    k = x.shape[1]
    names = [f"x{i}" for i in range(k)]
    first = int(name.split("[")[1].split(",")[0])
    y = np.where(np.arange(n) >= first, 5.0, 1.0 + np.arange(n) % 8)
    a = np.arange(n) % 2
    digest = hashlib.sha256()
    results = []

    def design(label, time, h):
        return np.column_stack(
            [
                h[key] if key in h else np.full(len(h), z[0, i])
                for i, key in enumerate(names)
            ]
        )

    for w in (np.ones(n), rng.permutation(np.geomspace(1e-4, 1e4, n))):
        for j in range(12):
            r, c = rng.permutation(n), rng.permutation(k)
            u = np.resize([1.0, -1e3, 0.003, 7.0], k) if j % 2 else np.ones(k)
            z = x[r][:, c] * u
            one = np.ones((n, 1))
            g, l, b = _row_support(z[:, None, :], w[r], one, one)
            digest.update(l.tobytes() + b.tobytes())
            if j:
                continue
            df = pd.DataFrame(z, columns=names).assign(A=a[r], Y=y[r], weight=w[r])
            try:
                fit = LTMLE(
                    {"always": 1},
                    n_folds=1,
                    random_state=0,
                    treatment_learner=LogisticRegression(),
                    outcome_learner=LinearRegression(),
                    q_bounds=(-1.0, 12.0),
                    msm=MSM(
                        design=design,
                        terms=tuple(names),
                        design_kind="known",
                        link="identity",
                    ),
                ).fit(
                    df, treatment=["A"], baseline=names, outcome="Y", weights="weight"
                )
            except ValueError as e:
                results.append(str(e)[:160])
                continue
            out = [fit.estimates[f"msm_regimen[{names[i]}]"] for i in c.argsort()]
            results.append(
                [
                    [
                        e.inference,
                        e.supplies_inference,
                        np.array([e.psi, e.variance]).tobytes().hex(),
                    ]
                    for e in out
                ]
            )
    print(json.dumps([name, digest.hexdigest(), results]), flush=True)
