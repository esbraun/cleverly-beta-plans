import sys; sys.path.insert(0,'/tmp/claude-0/a3')
from common import *
from cleverly import AdaptiveTMLEMethod, Targeting, CrossFitting, Inference, Runtime, ModelSpec, TMLEMethod, CausalStudy, InterventionalMediation, MediatedTreatment
from tests.unit import _capability_sweep_support as sweep
from tests.unit.test_mediation_refusals import _study

print("== 348 Adaptive TMLE (AdaptiveTMLEMethod construction)")
cases = {
 "targeting.fluctuation=linear": lambda: AdaptiveTMLEMethod(targeting=Targeting(fluctuation="linear")),
 "targeting.nuisance_bound": lambda: AdaptiveTMLEMethod(targeting=Targeting(nuisance_bound=0.05)),
 "targeting.q_bounds": lambda: AdaptiveTMLEMethod(targeting=Targeting(q_bounds=(0.0,1.0))),
 "inference.n_bootstrap": lambda: AdaptiveTMLEMethod(inference=Inference(n_bootstrap=10)),
 "inference.simultaneous": lambda: AdaptiveTMLEMethod(inference=Inference(simultaneous=True)),
 "runtime.n_jobs": lambda: AdaptiveTMLEMethod(runtime=Runtime(n_jobs=2)),
 "cross_fitting.stratify_by": lambda: AdaptiveTMLEMethod(cross_fitting=CrossFitting(n_folds=5, stratify_by="none")),
 "models.density_bins": lambda: AdaptiveTMLEMethod(models=ModelSpec(density_bins=4)),
 "models.censoring_learner": lambda: AdaptiveTMLEMethod(models=ModelSpec(censoring_learner=None, density_bins=6)),
}
for k,f in cases.items(): check("348 "+k, f, "MethodConfigurationError","invalid_declaration","does not|Remove")

print("== 382 Mediation (planned_fits / estimate)")
effect = _study().identify(InterventionalMediation())
over = {"nuisance_bound":0.05, "density_bins":8, "isotonic":True, "ratio_trim":0.1, "target_weights":True, "max_memory_bytes":10**9, "n_jobs":2, "stratify_by":"none", "hazard_pooling":"pooled", "band_scale":"std", "variance":"x"}
for k,v in over.items():
    check("382 "+k, lambda k=k,v=v: effect.planned_fits(**{k:v}), "MethodConfigurationError", None, None)
