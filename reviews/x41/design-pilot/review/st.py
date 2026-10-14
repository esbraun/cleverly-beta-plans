import warnings; warnings.simplefilter("ignore")
from tests.studies import sequential_baselines_properties as p
from tests.studies import canonical_sequential_baselines as s
for law,n in (("D2",2000),("G",2000),("D2S",2000),("GM",2000)):
    f=p.draw(law,n,123)
    for est in (("ice",) if law=="GM" else s.ESTIMATORS):
        r=s.fit(est,law,f)
        e=[v for k,v in p.TARGETS.items() if k.startswith(f"{est}_{law.lower()}_")][0][0]
        x=r[e]; print(law, est, e, [a for a in ("status","inference_status") if hasattr(x,a)], getattr(x,"status",None) or getattr(x,"inference_status",None))
    if law=="G":
        r=s.fit("hajek",law,f,mechanism=s.FixedMechanismGLM()); x=r["ey_regimen[treat_all]"]; print("K2", getattr(x,"status",None) or getattr(x,"inference_status",None))
