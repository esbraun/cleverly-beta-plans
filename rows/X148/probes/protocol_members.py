import sys,warnings;sys.path.insert(0,'/home/user/cleverly-tmle')
import matplotlib;matplotlib.use('Agg')
from tests.unit.test_plotting_result_matrix import FAMILIES
from cleverly import CausalResult
import typing
members = [m for m in dir(CausalResult) if not m.startswith('_')] + list(CausalResult.__annotations__)
members = sorted(set(members))
seen={}
for n in ['point_tmle_repeats','ltmle_repeats','continuous_survival','continuous_longitudinal','adaptive_tmle','effect_curve','dose_response','dose_response_study','mediation_interventional','structural_nested_mean','blip_projection','riesz_point_analytic']:
    with warnings.catch_warnings():
        warnings.simplefilter('ignore');r=FAMILIES[n]()
    t=type(r).__name__
    if t in seen: continue
    miss=[m for m in members if not hasattr(r,m)]
    seen[t]=1
    print(t, isinstance(r,CausalResult), "missing:", miss)
