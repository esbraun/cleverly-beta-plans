"""Only refit the six widened draws to recover the actual node coefficient."""

from importlib import import_module
from time import process_time

import numpy as np
import pandas as pd
from cleverly.longitudinal.sequential import boundary_coefficient

for key, hits in [
    ("ltmle_survival", [(129, 2, 0, 57), (593, 2, 0, 52)]),
    ("ltmle_survival_crossfit", [(416, 2, 0, 47), (555, 2, 0, 49)]),
    ("ltmle_repeated", [(693, 2, 1, 64), (1147, 3, 1, 49)]),
]:
    m = import_module("tests.studies.canonical_" + key)
    r = m.STUDY
    df = pd.read_parquet(r.artifacts / "replicates.parquet")
    df = df[df.implementation == r.implementation].copy()
    df["new"] = df.std_error
    print(key, r.publication_policy, r.margins.se_ratio_sanity)
    for rep, t, a, count in hits:
        f, _ = m.draw_scenario(m.SCENARIO, m.PRIMARY_N, rep)
        res = m.fit_cleverly(f)
        print(rep, m.RULE_LABEL, list(res.fits))
        fit = next(
            v
            for v in res.fits.values()
            if v.regimen.label == m.RULE_LABEL and v.horizon == t
        )
        c = boundary_coefficient(fit, t)
        mask = (c != 0) & (f[f"A{t}"].to_numpy() == a)
        print(mask.sum(), count, np.unique(f[f"Y{t}"][mask]))
        assert mask.sum() == count
        h = 1 - 0.025 ** (1 / count)
        v = h * (1 - h) * (c[mask] @ c[mask]) / len(c) ** 2
        names = [name for name in res if m.RULE_LABEL in name and f"t={t}" in name]
        print(
            v,
            [
                (name, res[name].inference, str(res[name].support)[:95])
                for name in names
            ],
        )
        assert len(names) == 2
        take = (df.replicate == rep) & df.estimand.isin(names)
        df.loc[take, "new"] = np.sqrt(df.loc[take, "std_error"] ** 2 + v)
    for name, g in df.groupby("estimand"):
        if (g.new != g.std_error).any():
            sd = g.inference_estimate.std()
            print(name, len(g), g.std_error.mean() / sd, g.new.mean() / sd)
    print(process_time())
