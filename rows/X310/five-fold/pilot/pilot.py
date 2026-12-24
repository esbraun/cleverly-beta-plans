"""Sizing pilot of five-fold-cvtmle on its own seeds. Usage: pilot.py OUT REPS JOBS"""
import dataclasses, sys, time, warnings
warnings.filterwarnings("ignore")
import pandas as pd
from tests.studies import canonical_cvtmle as c, cvtmle_properties as cp
from tests.studies import five_fold_cvtmle as s, five_fold_cvtmle_properties as p
from tests.studies.evidence.properties import PropertyBatch
from tests.studies.evidence.seeds import draw_replicate
from tests.studies.evidence import replication
from tests.studies.evidence.performance import independent_performance_tests
out, reps, jobs = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
rec = dataclasses.replace(s.STUDY, seed=2026122403, resampling_seed=2026122404)
def draw(sc, n, r): return draw_replicate(rec, s.draw_from_seed, sc, n, r)
if __name__ == "__main__":
    t = time.time()
    prim = c.fitted_rows(rec, draw, s.cleverly_rows, replicates=reps, n=1000, n_jobs=jobs)
    prim.rows.to_parquet(f"{out}/primary.parquet"); print("primary", time.time() - t, flush=True); t = time.time()
    cells = tuple(dataclasses.replace(x, replicates=reps) for x in p.shared_cells(rec))
    rows = PropertyBatch("shared", cells, cp.estimator("stacked", n_folds=5)).run(n_jobs=jobs)
    rows.to_parquet(f"{out}/shared.parquet"); print("shared", time.time() - t, flush=True); t = time.time()
    band = p.band_rows(n_jobs=jobs, replicates=reps, record=rec)
    band.to_parquet(f"{out}/band.parquet"); print("band", time.time() - t, flush=True)
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 50); pd.set_option("display.max_rows", 99)
    perf = independent_performance_tests(prim.rows, record=rec)
    print(perf[["scenario","estimand","standardized_bias","coverage","se_ratio","passed"]])
    sm = p.summarize_properties(pd.concat([rows, band], ignore_index=True))
    print(sm[[x for x in ("property","cell","n","bias","standardized_bias","coverage","rejection_rate","se_ratio","se_ratio_ci_lower","se_ratio_ci_upper","slope","slope_ci_lower","slope_ci_upper","coverage_gain_ci_lower","passed") if x in sm]].to_string())
