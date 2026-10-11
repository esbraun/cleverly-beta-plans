"""X17 failure-only probe: 2,000 draws per property cell and of the joint cell; records only failures."""
import sys, time, warnings, traceback
warnings.simplefilter("ignore")
sys.path.insert(0, "C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x17")
import cleverly
assert "beta-x17" in cleverly.__file__
from tests.studies import ctmle_oat_per_arm_properties as props
from tests.studies import oat_per_arm_laws as laws
from tests.studies.evidence.properties import PropertyCell, run_cells
from tests.studies import canonical_ctmle_oat_per_arm as study
DRAWS = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
for cell in props.cells():
    probe = PropertyCell(cell.property, cell.cell, cell.dgp, cell.outcome_learner, cell.treatment_learner,
                         cell.n, DRAWS, cell.seed, role=cell.role, estimand=cell.estimand, fit_kwargs=cell.fit_kwargs)
    t = time.time()
    rows = run_cells((probe,), props._estimator, n_jobs=1)
    print(cell.property, cell.cell, "failed", int(rows["failed_replicates"].iloc[0]), "of", DRAWS, round(time.time() - t), "s", flush=True)
    del rows
failed = 0
t = time.time()
for r in range(DRAWS):
    try:
        props._joint_replication((r, props.JOINT_N, DRAWS))
    except Exception as exc:
        failed += 1
        print("joint failure", r, type(exc).__name__, str(exc)[:200], flush=True)
print("simultaneous_coverage joint failed", failed, "of", DRAWS, round(time.time() - t), "s", flush=True)
for scenario in study.SCENARIO_LAWS:
    failed = 0
    for r in range(DRAWS):
        try:
            study._replicate((scenario, r, study.PRIMARY_N))
        except Exception as exc:
            failed += 1
            print("primary failure", scenario, r, type(exc).__name__, str(exc)[:200], flush=True)
    print("primary", scenario, "failed", failed, "of", DRAWS, flush=True)
