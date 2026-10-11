"""F1 T16 A/B bit-identity probe. Usage: python _f1_ab.py record|compare <worktree>.

Run from the x27 worktree with its own venv. Local-only, never committed.
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

WT = Path(sys.argv[2])
sys.path.insert(0, str(WT))
sys.path.insert(0, str(WT / "src"))

import cleverly  # noqa: E402

assert str(WT).replace("/", "\\").lower() in cleverly.__file__.lower(), cleverly.__file__

OUT = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_f1_ab")


def arrays_of(result) -> dict[str, np.ndarray]:
    out: dict[str, np.ndarray] = {}

    def steps(prefix, steps_):
        for step in steps_:
            p = f"{prefix}/t{step.time}"
            for name in ("pseudo_outcome", "initial", "targeted", "clever"):
                out[f"{p}/{name}"] = np.asarray(getattr(step, name))
            if step.regression_target is not None:
                out[f"{p}/regression_target"] = np.asarray(step.regression_target)
            out[f"{p}/epsilon"] = np.asarray(step.fluctuation.epsilon)

    for i, fit in enumerate(result.fits.values()):
        p = f"fit{i}"
        out[f"{p}/psi"] = np.asarray(fit.psi_scaled)
        out[f"{p}/ic"] = np.asarray(fit.influence_curve_scaled)
        out[f"{p}/cumulative"] = np.asarray(fit.cumulative)
        out[f"{p}/cumulative_unbounded"] = np.asarray(fit.cumulative_unbounded)
        steps(p, fit.steps)
    for i, msm in enumerate(result.msm_fits):
        p = f"msm{i}"
        out[f"{p}/beta"] = np.asarray(msm.beta)
        out[f"{p}/ic"] = np.asarray(msm.influence_curves)
        out[f"{p}/design"] = np.asarray(msm.fluctuation_design)
        for j, node in enumerate(msm.nodes):
            out[f"{p}/node{j}/epsilon"] = np.asarray(node.epsilon)
        for k, fit in enumerate(msm.fits):
            out[f"{p}/cell{k}/cumulative"] = np.asarray(fit.cumulative)
            steps(f"{p}/cell{k}", fit.steps)
    return out


def subjects():
    from tests.studies import (
        canonical_categorical_ltmle_crossfit as cat,
    )
    from tests.studies import (
        canonical_longitudinal_msm as lmsm,
    )
    from tests.studies import (
        canonical_ltmle_competing_crossfit as comp,
    )
    from tests.studies import (
        canonical_ltmle_crossfit as cf,
    )
    from tests.studies import (
        canonical_ltmle_survival_crossfit as surv,
    )
    from tests.studies import (
        canonical_weighted_ltmle_crossfit as wcf,
    )
    from tests.studies import (
        clustered_crossfit_ltmle as clu,
    )

    def plain(module, n):
        def run():
            frame, _ = module.draw_scenario(next(iter(module.STUDY.scenarios)), n, 0)
            return module.fit_cleverly(frame)

        return run

    from tests.studies import canonical_categorical_ltmle as cat_in
    from tests.studies import canonical_ltmle as base
    from tests.studies import canonical_ltmle_competing as comp_in
    from tests.studies import canonical_ltmle_survival as surv_in
    from tests.studies import canonical_weighted_ltmle as w_in

    yield "canonical-ltmle", plain(base, base.PRIMARY_N)
    yield "survival", plain(surv_in, surv_in.PRIMARY_N)
    yield "competing", plain(comp_in, comp_in.PRIMARY_N)
    yield "weighted", plain(w_in, w_in.PRIMARY_N)
    yield "categorical", plain(cat_in, cat_in.PRIMARY_N)
    yield "longitudinal-msm", plain(lmsm, lmsm.PRIMARY_N)
    yield "canonical-ltmle-crossfit", plain(cf, cf.PRIMARY_N)
    yield "survival-crossfit", plain(surv, surv.PRIMARY_N)
    yield "competing-crossfit", plain(comp, comp.PRIMARY_N)
    yield "weighted-crossfit", plain(wcf, wcf.PRIMARY_N)
    yield "categorical-crossfit", plain(cat, cat.PRIMARY_N)
    yield "clustered-crossfit", plain(clu, clu.PRIMARY_N)

    def logit_msm():
        from cleverly.longitudinal import LTMLE
        from cleverly.msm import MSM
        from tests.studies.canonical_ltmle import KnownLongitudinalMechanism, QuasiBinomialGLM

        frame, _ = lmsm.draw_scenario(lmsm.SCENARIO, lmsm.PRIMARY_N, 0)
        base = lmsm.declared_msm()
        model = MSM(
            design=base.design,
            terms=base.terms,
            weights=base.weights,
            weights_kind="known",
            design_kind="known",
            link="logit",
        )
        return LTMLE(
            lmsm.REGIMENS,
            msm=model,
            outcome_learner=QuasiBinomialGLM(),
            pseudo_learner=QuasiBinomialGLM(),
            treatment_learner=KnownLongitudinalMechanism("treatment"),
            censoring_learner=KnownLongitudinalMechanism("censoring"),
            n_folds=1,
            g_bounds=lmsm.G_BOUNDS,
            max_iter=100,
            tol=1e-10,
            random_state=0,
        ).fit(frame, **lmsm.COLUMNS)

    yield "logit-msm-in-sample", logit_msm

    from tests.studies import canonical_crossfit_longitudinal_msm as cfm

    for replicate in (0, 1):
        frame_r, _ = cfm.draw_scenario(cfm.SCENARIO, cfm.PRIMARY_N, replicate)
        yield f"cf-msm-r{replicate}", lambda frame=frame_r: cfm.fit_cleverly(frame)
    frame_b, _ = cfm.draw_scenario(cfm.SCENARIO, 800, 3)
    yield "cf-msm-simul", lambda frame=frame_b: cfm.fit_cleverly(frame, simultaneous=True)


def main(mode: str) -> None:
    OUT.mkdir(exist_ok=True)
    bad = 0
    for name, run in subjects():
        arrays = arrays_of(run())
        path = OUT / f"{name}.npz"
        if mode == "record":
            np.savez(path, **arrays)
            print(name, "recorded", len(arrays))
            continue
        saved = np.load(path)
        keys = set(saved.files)
        if keys != set(arrays):
            print(name, "KEYS DIFFER", sorted(keys ^ set(arrays))[:10])
            bad += 1
            continue
        diff = [k for k in sorted(keys) if not np.array_equal(saved[k], arrays[k], equal_nan=True)]
        print(name, "EQUAL" if not diff else f"DIFF {len(diff)}: {diff[:5]}")
        bad += bool(diff)
    print("FAILURES", bad)


if __name__ == "__main__":
    main(sys.argv[1])
