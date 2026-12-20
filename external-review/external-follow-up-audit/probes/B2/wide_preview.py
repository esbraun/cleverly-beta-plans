"""Add two public refit previews to the larger ATE run. See B2-wide-release.sh."""
import sys

import pilot_cell as cell

original_report = cell.report


def report_with_cost(r):
    original_report(r)
    base = dict(estimand=cell.ARMS[1], random_state=cell.SEED)
    sample = dict(**base, sample_limit=2000, n_replicates=20)
    for label, args, expected in (("full", base, 60), ("sample", sample, 61)):
        before = cell.FITS
        plan = cell.step("refits_"+label, lambda: r.diagnostics.planned_refits(**args))
        cell.emit("refit_plan", scope=label, refits=plan.total_refits,
                  learners=plan.total_learner_fits, table=plan.to_frame().to_string(index=False))
        cell.check(label+"_refits", before == cell.FITS and plan.total_refits == expected and
                   plan.total_learner_fits == expected*4, expected=expected)


if __name__ == "__main__":
    if cell.STAGE != "ate" or cell.N <= 10000:
        raise ValueError("larger ATE only")
    cell.report = report_with_cost
    try:
        sys.exit(cell.main())
    except cell.cl.CleverlyError as exc:
        cell.emit("stopped", status="library_refusal", error=type(exc).__name__,
                  detail=str(exc)[:2000])
        sys.exit(2)
