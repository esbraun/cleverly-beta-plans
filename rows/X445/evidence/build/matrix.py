"""Public route comparison with fixed exploratory frames only."""
from check import fit, data, hand, gap, names, product, np, R
from cleverly.estimators.serialize import loads,dumps
from tests.unit.test_policy_ratio_interval import _direct_gradient

for j,mode,c,w in product([3,2],range(5),range(2),range(2)):
    d=data(j,0)[0]
    f=fit(d,mode,c,w,targets=('ey1','ey0','ate') if mode>=3 else (*names,'ate','par'))
    checks=[gap(hand(f,[1]),f['ey1']),gap(hand(f,[1,-1]),f['ate'])]
    if mode<3:
        checks.append(gap(f.contrast(lambda x:x[0]-x[1],['ey_obs','ey0']),f['par']))
    options=[[.5,.5],[1,-.99],[1,.1]]+([[1,-1,.4]] if mode<3 else [])
    restored=loads(dumps(f))
    for g in options:
        a=hand(f,g)
        assert gap(a,hand(restored,g))==0
        if mode in (2,4):
            parts=[R.smooth_contrast(draw.estimates,lambda x:x@g,names[:len(g)],n=f.n,cluster=f.data.cluster,gradient=lambda x:np.array(g)) for draw in f._repeats]
            center=np.median([v.psi for v in parts])
            want=np.median([v.variance+v._added+(v.psi-center)**2 for v in parts])
            actual=a.variance if a.leverage is None else a.leverage.total_variance
            assert np.isclose(actual,want,rtol=1e-7,atol=1e-11),(actual,want)
        else:
            records=[f[k]._record for k in names[:len(g)]]
            assert np.isclose(a._mar.gross,_direct_gradient(records,g),rtol=1e-8,atol=1e-11)
    print(j,mode,c,w,*checks,flush=True)
    assert max(checks)<8e-14
