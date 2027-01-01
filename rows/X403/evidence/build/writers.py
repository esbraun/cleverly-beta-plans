"""Use independent smoke inputs only. The committed table selects the row names."""
from reports import *
import csv
from unittest.mock import patch
from tests.studies import longitudinal_repeated_crossfit_properties as p
from tests.studies import structural_nested_mean_repeated_properties as sn, snmm_few_folds as sf
from tests.studies import snmm_few_rows as rows, snmm_clustered_thin as thin
from tests.studies import canonical_shift_policies as shift, missingness_tilt_inference as tilt
from tests.studies import policy_ratio_interval as policy, blip_projection as blip
from tests.studies import msm_cumulative_bound as msm, _learned_rule_split_mean_law as rule
from tests.studies import ctmle_oat_per_arm_parametric_crossfit_properties as cross
from tests.studies import ctmle_oat_per_arm_parametric_extensions_properties as ext
from tests.studies import curve_levels_replay as replay, point_survival_properties as owner
from tests.studies.evidence import simultaneous as sim
from tests.unit import test_learned_rule_arms as arms, test_oat_repeated_stack as oat
warnings.simplefilter("ignore")
seed=740315
rng=lambda i:np.random.default_rng(seed+i)

def longitudinal():
    with (p.STUDY.artifacts/"properties.csv").open() as f:
        cells={r["cell"] for r in csv.DictReader(f) if r["cell"].endswith(("__draw_0","__single_draw","__second_draw_control"))}
    found={}
    def keep(items):
        for item in items:
            if item["cell"] in cells:found[item["cell"]]=item
    for i,(scenario,law) in enumerate(p.study.SCENARIO_LAW.items()):
        frame=p.study.sample(law,1000,seed+i)
        fit=p.study.fit_scenario(scenario,frame)
        for group in sorted({g for g,s,_ in p.CALIBRATION.values() if s==scenario}):
            keep(p._calibration_rows(group,scenario,fit,0,1000,1))
        if scenario=="law_s":keep(p._increment_rows(scenario,fit,0,1000,1))
    for i,law in enumerate(sorted({a for a,b,c in p.STABILITY.values()})):
        frame=p.study.sample(law,1000,seed+20+i)
        with patch.object(p,"stream_seed",return_value=seed+40+i):
            keep(p.stability_rows((law,0,1),frame))
    assert set(found)==cells,(cells-set(found))
    for name in sorted(found):print(name,digest(found[name]))
    return len(found)

def curve():
    from cleverly.longitudinal import estimator
    frame=owner.draw(replay.LABEL,replay.N,seed)
    calls=[]
    label=estimator._FitWidths.label
    def observe(widths,estimates):
        out=label(widths,estimates)
        calls.append((widths,estimates,out))
        return out
    with patch.object(estimator._FitWidths,"label",observe):
        result=owner.fit_label(replay.LABEL,frame)
    return replay._trace(owner,0,"head",frame,digest(frame.to_numpy()),calls,result)

def simultaneous():
    from dataclasses import replace
    f=t._fit(t.LTMLE,n_folds=5)
    es={k:replace(v,inference=sim.TRUNCATED) for k,v in f.estimates.items()}
    return sim.plugin_family(replace(f,estimates=es),list(es)).estimates

def missing():
    scenario=next(k for k,s in tilt.SCENARIOS.items() if s.cross_fit)
    frame=tilt.draw_from_seed(scenario,1000,seed)[0]
    fit=tilt.fit(frame,scenario,repeats=3)
    return tilt.initial_estimates(fit,tuple(fit.estimates))

def run(name,fn):
    try:
        result=fn()
        print(name,digest(result),result if isinstance(result,(float,int)) else "")
    except Exception as e:print(name,type(e).__name__,str(e)[:170])

def other():
    fit=structural()
    run("witness",lambda:[sn.witness_readings(fit,n) for n in fit.estimates])
    run("few-folds",lambda:[sf._repeat_summary(fit,n) for n in fit.estimates])
    run("few-rows",lambda:rows.kept_fit(rows.CELLS["weighted12"],rng))
    run("thin",lambda:thin.kept_fit(next(iter(thin.CELLS.values())),rng))
    run("shift",lambda:shift.reversed_ratio_control(shift.fit_cleverly(shift.draw_from_seed(shift.SCENARIO,1200,seed)[0])).estimates)
    run("policy",lambda:policy._attributable("paf_median",rng(10),seed))
    run("missing",missing)
    run("learned",lambda:rule.split_std_errors(arms.fit(cv_evaluation=False,repeats=3)))
    frame=blip.laws.draw("N",1800,seed)
    run("blip",lambda:blip.nuisance_errors(blip.run_oracle_fit(frame,seed),frame))
    run("msm",lambda:msm._one("C6",msm.law.draw("C6",rng(2)),msm.law.BOUNDS["C6"],seed,seed+1))
    f=oat._fit(oat.laws.BINARY_ACTIVE.sample(1500,seed)[0],repeats=3)
    run("cross",lambda:cross.shipped_ate_std_error(f))
    run("extensions",lambda:ext.shipped_std_error(f,"ate"))
    run("curve",curve)
    run("simultaneous",simultaneous)

run("longitudinal",longitudinal)
other()
