from dataclasses import replace
from tests.studies import canonical_hazard_time_varying_multinode as h
from cleverly._support import combine_support,experimental_for
from cleverly.study import _narrow_bands
d,_=h.draw_from_seed("multinode",2000,73192)
r=h.fit("multinode",d,simultaneous=True)
b=r.simultaneous
e=r[h.contrast_name("rule",3)]
f=experimental_for(e.support,"Flagged.")
keep={k:v for k,v in r.estimates.items() if v.components is None}
from types import SimpleNamespace as NS
print(round(e.std_error/e.variance**.5,3),len(keep))
for s in [combine_support([b.support,f]),b.support]:
    x=_narrow_bands(replace(r,simultaneous=replace(b,support=s)),keep,NS(runtime=NS(random_state=0)))
    print(x.support.label,"Flagged." in x.support.reason,round(x.critical_value,4))
from cleverly.inference.influence import median_estimates,carry_support,with_precedent_status
k=e.name
def merge(a,b):
    return median_estimates(with_precedent_status([{k:a},{k:b}]))[k]
u=replace(e,variance=e.variance*3)
print(round(u.std_error/u.variance**.5,3))
m=merge(e,u)
print(m.components,m._added)
for s in [experimental_for(m.support,"Median flag."),m.support]:
    print("Median flag." in carry_support({k:u},{k:replace(m,support=s)})[k].support.reason)
try: merge(e,replace(e,support=f))
except ValueError as err: print("different support records" in str(err))
from cleverly._inference_status import FEW_DECIDING_UNITS_STATUS
w=replace(e,inference=FEW_DECIDING_UNITS_STATUS)
print(merge(e,w).supplies_inference,merge(e,w)._added)
