import sys

import numpy as np
from cleverly.inference import median_estimates
from cleverly.inference.results import median_derived

from routes import (
    Transform,
    a,
    dumps,
    interval_reference,
    l,
    loads,
    missingness_tilt,
    original,
    show,
)

build = sys.argv[1] == "build"


def refuse(e, t, cluster):
    try:
        original(e, t, cluster=cluster)
    except ValueError as err:
        assert build and "transform_estimate" in str(err)
    else:
        assert not build


def check(e, cluster, pooled):
    if pooled:
        refuse(e, Transform.log(), cluster)
        return
    first = original(e, Transform.log(), cluster=cluster)
    show("log", first)
    refuse(first, Transform.logit(), cluster)
    m = median_estimates([{"x": e}] * 3)["x"]
    refuse(m, Transform.log(), cluster)
    print("replay", interval_reference(m))


names = ("ey1", "ey0")
for role, opts in [
    ("plain", {}),
    ("strata", {"strata": "W2"}),
    ("cluster", {"id": "group"}),
    ("weights", {"weights": "weight"}),
]:
    for missing in (False, True):
        frame = a._frame(n=400)
        frame["weight"] = 1 + frame.W2
        frame["group"] = np.arange(len(frame)) // 4
        if not missing:
            frame = frame.dropna().reset_index(drop=True)
        for repeats in (1, 2):
            print("case", role, missing, repeats, flush=True)
            model = a._estimator(
                names, cross_fit=repeats > 1, repeats=repeats, n_bootstrap=2
            )
            f = model.fit(
                frame,
                outcome="Y",
                treatment="A",
                covariates=["W1", "W2"],
                delta="Delta" if missing else None,
                **opts,
            ).single()
            cluster = f.data.cluster
            for fit in (f, loads(dumps(f))):
                e = fit["ey1"]
                assert e.bootstrap is not None
                show("fit", e)
                check(e, cluster, repeats > 1)
                mapped = fit.contrast(
                    l._mean_of_two,
                    list(names),
                    transform=Transform.logit(),
                    scale="level",
                )
                show("contrast", mapped)
                refuse(mapped, Transform.log(), cluster)
                if missing:
                    print(
                        missingness_tilt(fit, [0.0, 1.0]).to_frame().to_csv(index=False)
                    )
            draws = []
            for draw in f.repeats if repeats > 1 else [f]:
                replay, _ = model.retarget(f.data, draw.nuisance, estimands=names)
                check(replay["ey1"], cluster, False)
                draws.append(replay)
            show(
                "retarget",
                median_derived(
                    draws,
                    lambda d: d["ey1"],
                    transform=Transform.logit(),
                    cluster=cluster,
                ),
            )
print("complete")
