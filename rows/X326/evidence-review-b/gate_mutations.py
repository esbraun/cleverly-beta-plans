"""Do the shipped gates pass numbers that a stronger check would refuse? Mutates committed draws."""
import sys,numpy as np,pandas as pd
from tests.studies import ovb_limit_plain_properties as P
d=pd.read_parquet(sys.argv[1],filters=[("cell","in",["B5_ate_lower__measured","B5_ate_upper__measured"])])
base=P.summarize_properties.__wrapped__(d) if hasattr(P.summarize_properties,"__wrapped__") else None
def verdicts(x):
    s=P.summarize_properties(x); s=s[s.property.isin(["default_level_coverage","upper_level_coverage"])]
    return s[["property","cell","coverage","coverage_ci_lower","coverage_ci_upper","in_scope_share","in_scope_coverage","passed"]].round(5).to_string()
import types
P.PROPERTY_CELLS={k:tuple(c for c in v if c in set(d.cell)) for k,v in P.PROPERTY_CELLS.items()}
print("committed\n",verdicts(d))
w=d.copy(); w["covered_975"]=1; w["covered_995"]=1
print("97.5% limits infinitely wide\n",verdicts(w))
m=d.copy()
for c,g in m.groupby("cell"):
    i=g.index.to_numpy(); out=i[:1920]; ins=i[1920:]
    m.loc[out,["in_scope","covered","covered_975"]]=[0,1,1]; m.loc[ins,"in_scope"]=1
    m.loc[ins[:20280],"covered"]=1; m.loc[ins[20280:],"covered"]=0; m.loc[ins[:21200],"covered_975"]=1; m.loc[ins[21200:],"covered_975"]=0
print("mixture\n",verdicts(m))
