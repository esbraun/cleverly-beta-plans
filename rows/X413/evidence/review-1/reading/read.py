import numpy as np
from dataclasses import replace
from cleverly.inference.influence import ParameterEstimate as E, _over_limit
from cleverly.inference._hidden import Node, Population, PolicyRecord
from cleverly._support import Support
from cleverly.estimators._nuisance import UnfittedPropensity
from cleverly.interventions.learned import mean_over_splits
r=np.random.default_rng(413)
n=200
g=np.full((n,2),.5)
y=r.binomial(1,.5,n)
node=Node(r.integers(2,size=n),g,g,np.ones(n,bool))
p=Population(np.arange(n),np.ones(n),y,(1,None),(node,))
a=E("a",y.mean(),y-y.mean(),y.var()/n,n,n,support=Support("supported","ok"))
b=replace(a,support=Support("experimental","x"))
try:
    mean_over_splits([{"a":a},{"a":b}],variance=np.var)
except RuntimeError as e:
    print("different inference statuses or support records" in str(e))
for arm in (a,replace(a,_record=PolicyRecord(p,(g,),(g,),(y-.5,)))):
    d=E("d",0.,np.zeros(n),0.,n,n,bounds=(-1.,1.),components=(arm,arm))
    print(d.support.reason.split(".")[0])
try:
    UnfittedPropensity(np.full_like(g,np.nan),(0.,1.)).arm(1.)
except ValueError:
    print("unfitted raises")
f=[1.,1.4]
print(any(map(_over_limit,f)),_over_limit(np.median(f)))
v=np.repeat([.01,.99],[10,190])
w=1-v/v.clip(.05,.95)
print(round(w.mean()*.5/.04,3),round(abs(w).mean()*.5/.04,3))
