from rows import w,np
from tests.unit.test_longitudinal_incidence_total import panel,fit,names,L,rule
from cleverly.inference.results import transform_estimate,smooth_contrast
from cleverly.inference.delta import Transform
from dataclasses import replace
np.random.seed(88002)
d=panel(40)
d.loc[d.W==1,['P2','Q2']]=[1,0]
d.loc[d.W==1,['P1','Q1']]=[0,0]
d['B']=np.where(d.P1+d.Q1,np.nan,np.random.default_rng(408010).integers(2,size=len(d)))
opts=dict(plans=dict(rule=L.DynamicRegimen('rule',(rule,rule),rule_kind='known'),ctl=[0,0]),treatment=['A','B'],time_varying=[[],[]])
r=fit(d,**opts)
s=r[names("rule vs ctl")[0]]
assert s._added>0 and s._flag
print('original',s._added,s._hidden,s.plugin_std_error)
# Explicit copy tests main's constructor in isolation. This is not a screened contrast.
forced=replace(s,inference='constant_node_plugin')
print('explicit status replacement',forced._added,forced._hidden,forced.plugin_std_error)
for key in [names('rule vs ctl'),names('rule vs ctl')+names('ctl')]:
    tr=Transform('double',lambda x:2*x,lambda y:y/2,lambda x:2)
    def get(transform=None):
        return smooth_contrast(r.estimates,np.sum,key,n=r.n,transform=transform)
    a=get(tr)
    b=transform_estimate(get(),tr)
    assert a.inference==b.inference=='constant_node_plugin'
    assert a._incidence==b._incidence and a.to_dict()==b.to_dict()
    assert a.support==b.support and str(a.summary(detail='full'))==str(b.summary(detail='full'))
    aa,bb=w.freeze(a),w.freeze(b)
    print('different fields',[(k,aa[k],bb[k]) for k in aa if aa[k]!=bb[k]])
    assert a._inherited_flag and not b._inherited_flag
    print('direct',repr(a._inherited_flag),'later',repr(b._inherited_flag))
    print('hidden on display',a._flag,b._flag)
