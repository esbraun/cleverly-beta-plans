"""What main tells the user about one oversized interval: draw 33547 of k3_l2_censored_survival, 12 clusters."""
import sys,warnings; sys.path[:0]=['.']
from tests.studies import clustered_panel_laws as law, few_cluster_longitudinal_designs as D, few_cluster_longitudinal_msm as msm
n="k3_l2_censored_survival"; d=law.DESIGNS_BY_NAME[n]
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    r=msm.fit_draw("ltmle_cross_fitted_estimated_identity",d,12,law.draw(d,12,"unequal40",D.draw_seed(n,"unequal40",12,33547,"property",msm.SEED),latent="scaled"))
for q in msm.estimands(n):
    e=r.estimates[q.name]
    try: ci=[round(v,2) for v in e.ci]
    except Exception: ci="withheld"
    print(q.name,"psi",round(e.psi,3),"ci",ci,"df",e.reference_df,"plugin se",round(e.plugin_std_error,3),"status",getattr(e.inference,"status",e.inference))
for x in w: print(x.category.__name__,str(x.message)[:260])
s=getattr(r,'support',None); print(type(s)); print(str(s() if callable(s) else s)[:2500])
