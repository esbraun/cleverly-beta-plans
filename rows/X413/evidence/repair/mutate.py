"""From the library root run each targeted test after a single reversible edit."""
import subprocess
import sys
from pathlib import Path
T="estimators/tmle.py"
A="inference/_readings.py"
route="fitted_counts_follow_targeting"
score="one_score_and_one_count_per_arm"
changes=[
("calibrated",T,'(not records or (group == "mean" and raw_submodel is not None))','not records',route+'[tmle]'),
("limited",T,"raw = nuisance.propensity.values\n        bounded", "raw = nuisance.propensity.bounded(bounds)\n        bounded",route+'[tmle]'),
("tilted","estimators/iptw.py","(unlimited * part.spec.arm_weights[idx]).sum(axis=1)","part.mechanism[idx]",route+'[adaptive]'),
("divisor",A,"_divide(reading.shift, se)","_divide(reading.shift, previous.plugin_std_error)","variance_replacement_without_labels"),
("jackknife","inference/cluster_jackknife.py","return finish(out, estimates)","return out","variance_replacement_without_labels"),
("union","estimators/_arm_leverage.py","return finish(out)","return out","weighted_contrast_final_marks"),
("retention","longitudinal/estimator.py","record = _retention_record(record, data, fit, plan, mechanism, bounds)","pass","retention_under_requested_arm"),
("stay",A,"stay = (prior[live], allowed[live])","stay = (h, g)","natural_policy_stays"),
("cluster",A,"chance = np.bincount(inverse, weights=h * g) / mass","chance = g[np.unique(inverse,return_index=True)[1]]","cluster_order_and_weighted_chances"),
("controls","tests/studies/caution_counts.py","pending.discard(law)","pending.clear()","caution_counts:each_control_must_discriminate"),
("distance","_cautions.py","return low / high if high else 0.0","return high / low if low else 0.0","score_distance"),
("refits",T,"with variance_refit():\n            before, after","if True:\n            before, after",score),
("scores",T,"items = worst_score(items)","pass",score),
("trial","estimators/atmle_result.py",'if estimand.population == "trial" and error is not None:',"if False:","atmle_workflow:trial_counts_read_difference"),
("mediation","estimators/mediation.py","chance = np.column_stack((1 - shifted, shifted))","chance = nuisance.oof.g","mediation_incremental:exposure_cells_per_incremental_block"),
]
for name,file,old,new,case in changes:
    if len(sys.argv)>1 and name not in sys.argv[1:]: continue
    path=Path(file) if file.startswith("tests/") else Path("src/cleverly")/file
    original=path.read_text()
    assert original.count(old)==1, name
    module,_,test=case.rpartition(":")
    target=f"tests/unit/test_{module or 'cautions'}.py::test_{test}"
    try:
        path.write_text(original.replace(old,new))
        run=subprocess.run([sys.executable,"-m","pytest","-p","xdist.plugin","-q","--tb=short",target],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        lines=run.stdout.splitlines()
        print(name,target,run.returncode,lines[-1],flush=True)
        for line in lines:
            if line.startswith("E "): print(line[:180]);break
        if run.returncode!=1: print(lines[-4:],flush=True)
    finally:
        path.write_text(original)
        assert path.read_text()==original
