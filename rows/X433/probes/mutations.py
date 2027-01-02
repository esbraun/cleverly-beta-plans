from check import h, reserve, inspect, np, replace, patch
from tests.unit import test_policy_ratio_interval as test

# Extend the independent prefix enumerator with explicit row squares.
src=inspect.getsource(test._enumerated_fraction)
src=src.replace("reach = max(reach, abs(B / O - num / den))","""d=abs(B/O-num/den)
                        reach=max(reach,d)
                        if not len(y):
                            def s(b,o):
                                return norm.isf(alpha/2)*np.linalg.norm(-I/o+b*N/o**2)
                            reach=max(reach,np.sqrt(max(0,(d+s(num,den))**2-s(B,O)**2)))""")
ns=vars(test).copy()
exec(src,ns)
original=h._ratio_inputs
def one(i):
    rng=np.random.default_rng([433970122,1,i,84,39])
    n=12
    a=np.arange(n)%2
    y=np.array([np.nan]*4+[0.,1.,1.,0.]*2)
    w=rng.uniform(.2,2,n)
    w[-1]=0
    arm=test._record(a,y,0.,q=np.linspace(.01,.8,n),w=w)
    nat=replace(arm,chances=(np.full((n,2),.5),),response=np.ones((n,2)))
    F,D=rng.uniform(.01,.8,(2,n))
    B,O=np.average([F,D],axis=1,weights=w)
    I,N=ns["I"],ns["N"]=rng.normal(0,.02,(2,n))
    expected=ns["_enumerated_fraction"](arm,nat,B,O,.05,F,D)
    def check():
        z=reserve(arm,nat,.05,(-1/O,B/O**2),ratio=((n,B,O,F,D),),
                  grouped=(np.arange(n),(I,N)))
        np.testing.assert_allclose(z,expected,rtol=1e-9,atol=1e-10)
    with patch.dict(reserve.__globals__,{"_empty_squared":h._empty_squared}):
        with patch.object(h,"_empty_squared",wraps=h._empty_squared) as hook:
            with patch.dict(reserve.__globals__,{"_empty_squared":hook}):
                check()
                assert hook.called
    results=[]
    for k in range(4):
        def wrong(arm,nat,r,a):
            x=list(original(arm,nat,r,a))
            U=arm.predictions[0][:,a]
            x[k]=(1-x[0],nat.chances[0][:,a],U,U)[k]
            return tuple(x)
        with patch.dict(reserve.__globals__,{"_ratio_inputs":wrong}):
            try:
                check()
            except AssertionError:
                results.append(1)
            else:
                results.append(0)
    return results

d=np.array([one(i) for i in range(30)])
print(d.sum(0),np.flatnonzero(d.all(1)))
assert d.any(0).all()
