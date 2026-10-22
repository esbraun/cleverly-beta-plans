"""X83 drtmle-foldwise sizing pilot (design review, 2026-10-22).

Run from the cleverly-tmle checkout (branch claude/project-thread-aatzp5):

    cd /home/user/cleverly-tmle && source .venv/bin/activate
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
      PYTHONPATH=. python /home/user/cleverly-beta-plans/reviews/x83/sizing_pilot.py \
      --reps 400 --jobs <cores> --out <dir>/pilot.csv [--cells a,b,...]

Seeds come from stream_seed(STUDY, "x83_sizing_pilot", cell, r): a label no study stream
uses, so no pilot draw is a declared replication of drtmle-foldwise or of any registered
study.  Every cell fits the declared configuration of drtmle_foldwise(_properties) at HEAD;
``leak1500_*`` is the proposed n = 1,500 leak pair (same draw, both constructions) and
``strat_tc_*`` the stratified treatment_correct regime, both read for planning only.
The CSV is rewritten after every finished key, so an interrupted run keeps its rows.
"""

from __future__ import annotations

import argparse
import time
import warnings
from multiprocessing import Pool

import pandas as pd

CELLS = (
    "tc3000",  # primary treatment_correct, n = 3,000: ate, ey0, ey1
    "benkeser_order",
    "bivariate",
    "bivariate_oc",  # the bivariate reduction where its reduced mechanism is load bearing
    "k5",
    "adaptive_reduced",
    "leak1500",  # foldwise and pooled on one draw, n = 1,500
    "leak1000",  # the same pair at n = 1,000
    "oc3000",  # primary outcome_correct, n = 3,000: ate, ey0, ey1
    "multi_arm",
    "strat_oc",  # the declared stratified cell, outcome_correct
    "strat_tc",  # stratified treatment_correct, foldwise and pooled on one draw
)


def job(key: tuple[str, int]) -> list[tuple]:
    warnings.simplefilter("ignore")
    from tests.studies import canonical_stratified_drtmle as stratified
    from tests.studies import drtmle_foldwise as s
    from tests.studies import drtmle_foldwise_properties as p
    from tests.studies.evidence.seeds import stream_seed

    cell, r = key
    seed = stream_seed(s.STUDY, "x83_sizing_pilot", cell, r)
    start = time.time()
    rows: list[tuple] = []
    try:
        if cell == "tc3000":
            frame, truth = s.draw_paper("treatment_correct", 3_000, seed)
            fit = s.fit_cleverly(frame, "treatment_correct")
            for e in ("ate", "ey0", "ey1"):
                x = fit.estimates[e]
                rows.append((cell, "foldwise", e, r, float(x.psi) - truth[e], float(x.std_error)))
        elif cell in ("benkeser_order", "bivariate", "k5", "adaptive_reduced"):
            group = p.GROUPS[cell]
            (_, _, _, config) = group.fits[0]
            frame, truth = s.draw_paper("treatment_correct", group.n, seed, group.n_folds)
            x = s.fit_cleverly(frame, "treatment_correct", config).estimates["ate"]
            rows.append((cell, "foldwise", "ate", r, float(x.psi) - truth["ate"], float(x.std_error)))
        elif cell == "bivariate_oc":
            frame, truth = s.draw_paper("outcome_correct", 3_000, seed)
            x = s.fit_cleverly(frame, "outcome_correct", s.Fit(reduction="bivariate")).estimates["ate"]
            rows.append((cell, "foldwise", "ate", r, float(x.psi) - truth["ate"], float(x.std_error)))
        elif cell == "oc3000":
            frame, truth = s.draw_paper("outcome_correct", 3_000, seed)
            fit = s.fit_cleverly(frame, "outcome_correct")
            for e in ("ate", "ey0", "ey1"):
                x = fit.estimates[e]
                rows.append((cell, "foldwise", e, r, float(x.psi) - truth[e], float(x.std_error)))
        elif cell in ("leak1500", "leak1000"):
            frame, truth = s.draw_paper("treatment_correct", int(cell[4:]), seed)
            for arm in (s.FOLDWISE, s.POOLED):
                x = s.fit_cleverly(frame, "treatment_correct", s.Fit(reduced_crossfit=arm)).estimates["ate"]
                rows.append((cell, arm, "ate", r, float(x.psi) - truth["ate"], float(x.std_error)))
        elif cell == "multi_arm":
            from cleverly.validation.simulation import CoverageStudy

            mc = p.multi_arm_cell()
            study = CoverageStudy(
                dgp=mc.dgp,
                estimator=p._multi_arm_estimator(mc),
                n=mc.n,
                n_replicates=10**6,
                estimands=(mc.estimand,),
                fit_kwargs=dict(mc.fit_kwargs),
                seed=mc.seed,
                n_jobs=1,
            )
            out = study.run_replication(r, seed)
            (rec,) = [x for x in out if x.estimand == mc.estimand]
            rows.append((cell, "foldwise", "ate", r, rec.estimate - rec.truth, rec.std_error))
        elif cell in ("strat_oc", "strat_tc"):
            scenario = "outcome_correct" if cell == "strat_oc" else "treatment_correct"
            frame, truth = stratified.draw_from_seed(stratified.SCENARIO, p.STRATIFIED_N, seed)
            arms = (s.FOLDWISE,) if cell == "strat_oc" else (s.FOLDWISE, s.POOLED)
            for arm in arms:
                saved = p.STRATIFIED_SCENARIO
                p.STRATIFIED_SCENARIO = scenario
                try:
                    fit = p.stratified_fit(frame, s.Fit(reduced_crossfit=arm))
                finally:
                    p.STRATIFIED_SCENARIO = saved
                for label in stratified.ATE_LABELS:
                    target = stratified.ate_name(label)
                    x = fit[target]
                    rows.append((cell, arm, label, r, float(x.psi) - truth[target], float(x.std_error)))
        else:
            raise KeyError(cell)
    except Exception as error:  # a pilot records, it does not stop
        rows.append((cell, "error", repr(error)[:200], r, float("nan"), float("nan")))
    seconds = time.time() - start
    return [(*row, seconds) for row in rows]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reps", type=int, default=400)
    parser.add_argument("--start", type=int, default=0, help="first replication; extend a pilot with fresh r")
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--out", required=True)
    parser.add_argument("--cells", default=",".join(CELLS))
    args = parser.parse_args()
    cells = args.cells.split(",")
    keys = [(cell, r) for r in range(args.start, args.start + args.reps) for cell in cells]
    columns = ["cell", "arm", "estimand", "r", "error", "se", "seconds"]
    done: list[tuple] = []
    with Pool(args.jobs) as pool:
        for rows in pool.imap_unordered(job, keys):
            done.extend(rows)
            pd.DataFrame(done, columns=columns).to_csv(args.out, index=False)


if __name__ == "__main__":
    main()
