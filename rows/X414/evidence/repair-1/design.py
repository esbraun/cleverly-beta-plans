"""Exact-law calculations only. No simulation or seed selection."""
from tests import long_horizon_design as h
for term in ('intercept','duration'):
 print(term,'twice tail size',2*h.msm_tail(5,h.law_.L_R,term).n_kappa,flush=True)
for study,scenario,name in h.gated_rows():
 if study in ('S1','S2','S3'):
    print(study,scenario,name)
