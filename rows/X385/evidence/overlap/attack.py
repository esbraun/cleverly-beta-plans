"""Targeted challenges, no library writes. Use known proper-level fixtures only."""
from io import BytesIO
from dataclasses import replace
from pathlib import Path
import numpy as np
from extension import fit,late
from prototype import eligible,seen,old,P,install
from cleverly.estimators.serialize import _write,_read
from cleverly.inference.multiplier import band_member
from cleverly.inference.influence import _over_limit
from cleverly.plotting._core import estimate_interval
from tests.unit.test_constant_level import fit as simple,panel
from tests.studies.x334_parts import verify
from registered import c,f,possible,E
def contrast(r):return next(e for e in r.estimates.values() if e.scale=='difference')
def ids(e):return [x.name for x in e.components]

r=simple(panel(0,True),binary=True,reference='never')
e=contrast(r)
print('binary',e.inference,e.interval_scale,e._added,[x.inference for x in r.estimates.values()])
assert eligible(e) and verify(e)
for kind in ('rr','or'):
    x=r.ratio(*ids(e),kind=kind)
    print(kind,x.inference,x.supplies_inference)
    assert not x.supplies_inference
print('ordinary public band predicate before guard',band_member(e))
scaled=r.contrast(lambda x:100*x[0],[e.name],gradient=lambda x:np.array([100.]))
print('later scale before guard',scaled.inference,scaled._added)
print('plot',estimate_interval(e).lower,estimate_interval(e).upper)
for a,b in (e.components,e.components[::-1]):
    z=r.contrast(lambda x:x[0]-x[1],[a.name,b.name],gradient=lambda x:np.array([1.,-1.]))
    print('later',z.inference,z._added,z.ci)
    assert eligible(z) and np.isclose(z._added,e._added)
    for left,right in [(replace(a,_record=None),b),(a,replace(b,_record=None)),(a,replace(b,_record=a._record)),(a,replace(b,_record=replace(b._record,population=replace(b._record.population,target=(90,None)))))]:
        assert not eligible(replace(z,components=(left,right)))
assert e._added>0
mutant=replace(e)
object.__setattr__(mutant,'_added',0.)
assert not eligible(mutant)
print('missing, incompatible, identical and unpaid rejected')
for v in (1.3,1.3*(1+5e-10),1.3*(1+2e-9)):print('cut',v,_over_limit(v))
buf=BytesIO()
_write(r,buf)
buf.seek(0)
rr=_read(buf,operation='load')
re=contrast(rr)
assert (re.inference,re._added,re.std_error,re.ci,re.pvalue)==(e.inference,e._added,e.std_error,e.ci,e.pvalue)
assert late(rr,re).ci==e.ci
print('saved',re.inference,re.ci,'size',len(buf.getvalue()))
P.__post_init__=old
for label,x in [('cost',simple(panel(),reference='never')),('clusters',fit('one',1,406,cluster=True)[0]),('repeats',fit('one',1,406,repeats=3)[0])]:
    v=contrast(x)
    print(label,v.inference,v.interval_scale,v._added)
    assert not v.supplies_inference
spec=next(x for x in f.cells(c.STUDY.slug) if x.label=='policy_pair')
for i in range(1750,2000):
    d=c._sample(spec.label,spec.n,spec.seed(i))
    if not possible(spec.label,d[0]):continue
    before=c._fit_longitudinal(*d)[0]
    real=E._level_details
    E._level_details=lambda *a,**k:()
    try:q,t=c._fit_longitudinal(*d)
    finally:E._level_details=real
    print('policy_pair',i,spec.seed(i),before.inference,q._hidden,q._added,q._hidden_factor,q.ci,t)
    assert q._hidden>0 and not eligible(q)
    install()
    assert not c._fit_longitudinal(*d)[0].supplies_inference
    break
