import warnings
from tests.studies import clustered_panel_laws as L, few_cluster_longitudinal_designs as S

d = L.DESIGNS[8]
f = L.draw(d, 12, "equal40", 418927650000000001)
with warnings.catch_warnings(record=True) as w:
    warnings.simplefilter("always")
    r = S.subject(d, 12, "ltmle_in_sample", "estimated").fit(f, id=L.ID, **L.columns(d))
print([type(a.message).__name__ for a in w])
for k,x in r.estimates.items():
    print(k,x.plugin_std_error,x.psi,x.ci,x.support.label,x.effective_clusters,x.estimand_floor,
          x.cautions,x._readings)
