from pathlib import Path
import math,json
import pandas as pd
from scipy.stats import norm,binom,beta
from collections import defaultdict
from tests.studies import few_cluster_floor as floor
n=8000
v=defaultdict(list)
for line in Path(__file__).with_name("budget.txt").read_text().splitlines():
    d=json.loads(line)
    assert d["lost"]==0
    v[d["key"][0]].append(d["cpu"]*n/2/3600)
print("hours",sum(map(sum,v.values())))
for name,L in v.items():
    assert len(L)==9
    print(name,sum(L),max(L),sorted(L,reverse=True)[::4],2*sum(sorted(L,reverse=True)[::4]))
z=norm.ppf(.995)
p1=floor.g1_pass_probability(.925,n)
p2=floor.bias_pass_probability(.1,n)
p3=norm.cdf(.1*math.sqrt(n)/.22-z)
p4=norm.cdf(.1*math.sqrt(n)/.84-z)
print("components",p1,p2,p3,p4,"per cell union",1-sum(1-p for p in (p1,p2,p3,p4)))
print("union over 504",1-504*sum(1-p for p in (p1,p2,p3,p4)))
print("inherited boundary",floor.boundary_pass_probability(n)**252)
p=Path("tmle/tests/canonical/few_cluster_point_estimands")
c=pd.read_csv(p/"pilot-clause-one.csv")
print("licensed",c[(c.kind=="log_crr_projection")&c.licensed].groupby("family").apply(lambda x:list(zip(x.law,x.estimand))).to_dict())
a=pd.read_csv(p/"property-timing.csv")
print("old full hours",a.cpu_seconds.sum()/3600,"old subset hours",a[a.option=="projection_log_ratio"].cpu_seconds.sum()/3600)
print("control projected upper",beta.ppf(.995,round(.888*60000)+1,round(.112*60000)))
print("R",n,"G1 critical",floor.g1_threshold(n))
