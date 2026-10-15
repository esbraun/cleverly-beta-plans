import warnings; warnings.simplefilter("ignore")
from cleverly.learners import GLM
from tests.studies import canonical_sequential_baselines as s
from tests.studies import sequential_baselines_laws as laws
from tests.studies import sequential_baselines_properties as p
f=laws.D2.support_frame.copy(); f["w"]=f["prob"]
for lab in ("static_12","rule","policy","static_00"):
    name,truth=p.TARGETS[f"ice_d2_{lab}"]
    r=s.fit("ice","D2",f,weights="w",outcome=GLM())
    print("ICE main terms", lab, f"{r[name].psi-truth:+.2e}")
