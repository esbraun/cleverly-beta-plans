"""Combined options on initial fits, bootstrap, persistence and both bound replays."""

from dataclasses import replace
from pathlib import Path
import warnings

import numpy as np
import cleverly
from tests.unit import test_longitudinal_incidence_total as t

assert Path(cleverly.__file__).resolve().is_relative_to(Path("tmle/src").resolve())
print(Path(cleverly.__file__).relative_to(Path.cwd()).as_posix())
warnings.simplefilter("ignore")
links = {
    "identity": lambda z: z,
    "log": np.exp,
    "logit": lambda z: 1 / (1 + np.exp(-z)),
}


def projected(r):
    names = [f"msm_regimen[{k}, {c}]" for c in "PQ" for k in ("base", "effect")]
    g = links[mode]
    return r.contrast(
        lambda x: g(x[0] + 7 * x[1]) + g(x[2] + 7 * x[3]), names, scale="level"
    )


count = 0
for mode in ["static", "dynamic", "iterated", *links]:
    for w in (0.0, 1.0):
        static = mode == "static"
        d = t.survivor(t.panel(150, static=static))
        d["C1"] = d["C2"] = 1
        d.loc[148, "C2"] = 0
        d.loc[148, ["P2", "Q2"]] = np.nan
        d["Z"] = d.index % 3
        d.wt = np.linspace(0.1, 1.9, len(d))
        d.loc[149, "wt"] = w
        opts = dict(
            weights="wt",
            id="cl",
            censoring=["C1", "C2"],
            baseline=["W", "Z"],
            n_bootstrap=40,
            hazard=mode in ("static", "dynamic"),
            plans=t.STATIC if static else t.PLANS,
        )
        if mode in links:
            opts.update(
                msm=t.MSM(
                    design=t.design,
                    terms=("base", "effect"),
                    design_kind="known",
                    link=mode,
                ),
                reference=None,
                horizons=[2],
            )
        r = t.fit(d, **opts)
        for result in [r, t.loads(t.dumps(r))]:
            assert all(e.bootstrap is not None for e in result.estimates.values())
            for view in (
                result,
                *(
                    replace(
                        result,
                        estimates=t.E._refit_bound(
                            result, result.repeats[0], bounds
                        ).estimates,
                    )
                    for bounds in [result.config.g_bounds, (0.1, 0.9)]
                ),
            ):
                e = projected(view) if mode in links else t.total(view)
                assert bool(e._incidence) == (w == 0)
                if not w:
                    path = next(v.path for v in e._incidence if v.path.label == "rule")
                    assert path.full and path.supplemented == static
                print(mode, w, e.inference, e.supplies_inference, flush=True)
                assert e.supplies_inference == bool(w or static)
                count += 1
print(count, "fit and replay results checked")
