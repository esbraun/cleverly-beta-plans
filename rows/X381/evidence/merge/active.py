"""Check the active case found by scores.py against the full joint linear record."""
from pathlib import Path
import sys
source=Path(__file__).with_name('scores.py')
exec(source.read_text().split("if 'search'")[0])
d=frame(pattern(240,0.,1.),binary=False,seed=1)
(fit,rows,_),k=capture(d,'difference',cluster='psu')
s=d.W.to_numpy().copy()
s[d.psu==3]+=10
z=d.W.to_numpy()**2
calls.clear()
observed=[]
orig=ec.correct
def check(pieces,jac,n,**kw):
    assert jac.shape==(7,7) and pieces[-1].loading.shape==(7,3)
    result=orig(pieces,jac,n,**kw)
    x=L.first_order_curve(pieces,jac,n)
    if calls:
        y=L._linear_correct(pieces,jac,n,**kw).curve
        (a,)=calls
        assert 0<a<1
        np.testing.assert_allclose(result.curve,a*y+(1-a)*np.sqrt(2+np.sqrt(2))*x,atol=1e-13)
        print('linear',hashlib.sha256(y.tobytes()).hexdigest())
    else: print('linear',hashlib.sha256(result.curve.tobytes()).hexdigest())
    observed.append((result,x))
    return result
ec.correct=check
a=shipped(fit,rows,{'S':s,'Z':z},**k)
(record,x),=observed
est=list(a.estimates.values())
est=est[:3]+list(a.compared.estimates.values())+est[3:]
for i,e in enumerate(est):
    p,=e.deciding
    assert p.design is record.design
    c=p.coefficients
    if i<6:
        want=np.eye(7)[i]
        if i%3:
            v=s if i<3 else z
            j=i//3*3
            want[j+2]=(-v.mean() if i%3==1 else 1)/v.std()
        np.testing.assert_allclose(c,want,atol=1e-14)
    else:assert np.count_nonzero(c)==1 and c[-1]>0
    np.testing.assert_allclose(e.influence_curve,record.curve@c,atol=1e-12)
    np.testing.assert_allclose(e.score_offset,((record.curve-x)@c).mean(),atol=1e-11)
joint=L.combine([(1,est[1].deciding[0]),(.5,est[5].deciding[0]),(-2,est[-1].deciding[0])])
np.testing.assert_allclose(record.curve@joint.coefficients,est[1].influence_curve+.5*est[5].influence_curve-2*est[-1].influence_curve,atol=1e-12)
report('active',a)
