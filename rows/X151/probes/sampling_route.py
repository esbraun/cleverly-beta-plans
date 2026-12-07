"""X151 scale route: the point TMLE under each sampling design X151 owns, at the harness workload.

route_options: design in {"weights", "cluster", "two_phase_declared", "two_phase_fitted",
"case_control", "replicate_brr", "replicate_jk1"}; cross_fit (default True). The cluster design
needs data {"clusters": 2000}. The frame is the harness point law; this route adds the design
columns with a fixed seed. Case-control keeps every case and two controls per case.
"""
import numpy as np
import pandas as pd
from harness.routes import Context, Workload


def build(ctx: Context) -> Workload:
    import cleverly
    from cleverly import ATE, CaseControl, CausalStudy, PointTreatment, ReplicateDesign

    opts = ctx.options
    kind = opts["design"]
    cf = bool(opts.get("cross_fit", True))
    frame = ctx.frame.copy()
    rng = np.random.default_rng(151)
    base = dict(ctx.truth.design)
    y = base["outcome"]
    kw = dict(outcome_learner=ctx.outcome_learner(True), treatment_learner=ctx.treatment_learner(),
              random_state=ctx.random_state, cross_fit=cf)
    if kind == "weights":
        frame["w"] = rng.lognormal(0.0, 0.5, len(frame))
        base["weights"] = "w"
    elif kind == "cluster":
        base["cluster"] = "cluster"
    elif kind.startswith("two_phase"):
        frame["pi"] = np.where(frame[y] == 1, 0.8, 0.3)
        frame["C"] = (rng.random(len(frame)) < frame["pi"]).astype(float)
        adj = list(base["adjustment"])
        late = adj[-10:]  # the last ten covariates are measured only on phase two
        frame.loc[frame["C"] == 0.0, [base["treatment"], *late]] = np.nan
        base.update(phase_two="C", phase_one=tuple([*adj[:-10], y]))
        if kind == "two_phase_declared":
            base["sampling_probability"] = "pi"
        kw.update(sampling_learner=ctx.learner_for(True), phase_one_learner=ctx.learner_for(False))
    elif kind == "case_control":
        prev = float(frame[y].mean())
        cases = frame[frame[y] == 1]
        controls = frame[frame[y] == 0].sample(n=min(2 * len(cases), int((frame[y] == 0).sum())), random_state=151)
        frame = pd.concat([cases, controls], ignore_index=True)
        base["case_control"] = CaseControl(prevalence=prev)
    elif kind.startswith("replicate"):
        from scipy.linalg import hadamard
        frame["w"] = rng.lognormal(0.0, 0.3, len(frame))
        psu = np.arange(len(frame)) % 100
        frame["psu"], frame["stratum"] = psu, psu // 2
        cols = {}
        if kind == "replicate_brr":
            half = hadamard(64)[:, 1:51][:, psu // 2].T > 0
            for r in range(64):
                cols[f"rep{r}"] = frame["w"].to_numpy() * np.where((psu % 2 == 0) == half[:, r], 2.0, 0.0)
            spec = ReplicateDesign(columns=tuple(cols), type="BRR", strata="stratum", degf=50)
        else:
            for g in range(100):
                cols[f"rep{g}"] = frame["w"].to_numpy() * np.where(psu == g, 0.0, 100 / 99)
            spec = ReplicateDesign(columns=tuple(cols), type="JK1")
        frame = pd.concat([frame, pd.DataFrame(cols, index=frame.index)], axis=1)
        base.update(weights="w", cluster="psu", replicates=spec)
        kw["outcome_by_arm"] = True
    else:
        raise ValueError(kind)
    study = CausalStudy(frame, design=PointTreatment(**base))
    effect = study.identify(ATE())
    return Workload(plan=lambda: effect.planned_fits(**kw), fit=lambda: effect.estimate(**kw),
                    report=lambda r: (str(r.summary()), r.to_frame()))
