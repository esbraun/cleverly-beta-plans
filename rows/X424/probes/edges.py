"""Zero residual denominator, endpoint rounding and signed fold average."""
import numpy as np
import reset as z
from reset import s,patch

def empty(O):
    a=np.ones(1)
    z.after.clear()
    R=z.reach(a,np.array([np.nan]),.05,None,a,0*a,.5*a,.5*a,np.array([0]),[(.05,O)])
    print(O,R,z.after)
    return R

for O in (.25,np.nextafter(.25,0.),np.nextafter(.25,1.),.20):
    assert np.isclose(empty(O),.05/O-.05/(O+.25)) and len(z.after)==1
assert empty(.25+2**-40)>1e10 and not z.after
assert z.change(.05,.25,.05,.25,0,0) is None
assert z.change(.05,.25,0,.25,0,.025*.25)==.05/.25-.05/(.025*.25)
for pred in (1.,np.nextafter(1.,0.)):
    print('endpoint',z.change(.05,.25,0,.25*pred,0,.025*.25))

a=np.ones(2)
b=np.array([.05,.12])
o=np.array([.15,.2])
pred=np.array([.95,.2])
g=np.array([.25,.4])
r=z.reach(a,0*a,.05,None,a,0*a,g,pred,np.arange(2),list(zip(b,o)))
d=b/o-b/(o+g*(1-np.sqrt(.025)-pred))
print('signed',d,r,abs(d).mean())
np.testing.assert_allclose(r,abs(d.mean()))
with patch.object(s.res,'attributable',z.bind):
    f=s.fit('few',5,'strata')[0]
    print([(k,e.std_error) for k,e in f.estimates.items() if k.startswith('paf')])
