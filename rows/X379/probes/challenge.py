"""Numerical adversaries, byte parity, and an independent likelihood optimum."""
from amend import retry as r, kernel
from scipy.optimize import root
from scipy.special import expit
import numpy as np
import pickle

def oracle(v,y,w,d,test):
    # QR of Chebyshev columns on the observed interval. Solve the score
    # by Levenberg-Marquardt, independently of the Newton fit and its origin.
    mid = (v.min()+v.max())/2
    width = np.ptp(v)/2
    def design(x):
        return np.polynomial.chebyshev.chebvander((x-mid)/width,d)
    Q,R = np.linalg.qr(design(v))
    w = w/w.max()
    def score(h):
        return Q.T@(w*(expit(Q@h)-y))
    def jac(h):
        p = expit(Q@h)
        return Q.T@((w*p*(1-p))[:,None]*Q)
    sol = root(score,np.zeros(d+1),jac=jac,method='lm',options={'xtol':1e-13})
    assert sol.success and max(abs(sol.fun))<1e-11
    return expit(design(test)@np.linalg.solve(R,sol.x))

def same(a,b,q):
    for name in ('coef_','classes_','score_norm_','converged_'):
        u,v = map(lambda f: np.asarray(getattr(f,name)),(a,b))
        assert (u.dtype,u.shape,u.tobytes())==(v.dtype,v.shape,v.tobytes())
    assert pickle.dumps(a.diagnostics_)==pickle.dumps(b.diagnostics_)
    assert r.predict(a,q).tobytes()==b.predict(q).tobytes()
    assert a.predict_proba(q).tobytes()==b.predict_proba(q).tobytes()

def trial(q,y,w=None,d=3,test=None):
    if w is None: w=np.ones(len(q))
    old=r.M(degree=d)
    try: r.base(old,q,y,w)
    except (r.p.DataError,np.linalg.LinAlgError): old=None
    try: f=r.M(degree=d).fit(q,y,w)
    except r.p.DataError as err:
        assert old is None, str(err)
        return str(err)[:32],0
    if old is not None:
        same(old,f,q)
        return 'same',0
    assert hasattr(f.diagnostics_,'retry')
    if test is None: test=q
    ref=oracle(f.design_matrix(q)[:,1],y,w,d,f.design_matrix(test)[:,1])
    err=max(abs(ref-f.predict(test)))
    assert err < 1e-10, err
    assert pickle.loads(pickle.dumps(f)).predict(test).tobytes()==f.predict(test).tobytes()
    return 'recovered',err

def panel():
    for c in (0,-4,-7,-9):
        for s in (.1,.3,1):
            out=[]
            for seed in range(200):
                g=np.random.default_rng(seed)
                x=g.normal(size=400)
                out.append(trial(expit(c+s*x),g.binomial(1,expit(x))))
            assert all(k in ('same','recovered') for k,e in out)
            print(c,s,sum(k=='same' for k,e in out),sum(k=='recovered' for k,e in out),max(e for k,e in out))

def attack():
    g=np.random.default_rng(1)
    x=g.normal(size=400)
    a=g.binomial(1,expit(x)).astype(float)
    for c in (-.85,4,9,13):
        p=expit(c)
        q=p+np.spacing(p)*g.integers(-3,4,len(x))
        two=np.where(x>0,p,np.nextafter(p,1.))
        for name,u,d,y in [('noise',q,3,a),('adjacent',two,1,a),('flat',two,1,a*0+.5)]:
            r.audit.clear()
            k,e=trial(u,y,d=d)
            print(c,name,k,'s rho ratio and noise',[(s/rho,h) for s,_,h,rho in r.audit])
            assert k in ('input rounding','collinear')
    q=expit(-9+.001*x)
    w=np.ones(len(x))
    w[0]=1e-320
    for name,u,y,t in [('tiny',q,a,w),('one',q,(np.arange(len(x))==0)*1.,None),
                       ('five',q,(np.arange(len(x))<5)*1.,None),
                       ('cut',q,x>0,None),('quasi',expit([-2,-1,0,0,1,2]),np.array([0,0,1,0,1,1]),None),
                       ('narrow',expit(-1+1e-9*x),a,None)]:
        print(name,trial(u,y,t))
    for c in (-13.75,13.75,13):
        for s in (.1,.001):
            u=expit(c+s*x)
            print('edge',c,s,trial(u,a))
    for scale in (.001,.01):
        print('fold',scale,trial(expit(-9+scale*x),a,test=expit(-9+scale*2*x)))
    # Probe a raw success at the origin separately from retry admission.
    u=np.where(x>0,.5,np.nextafter(.5,1.))
    print('origin d1',trial(u,a,d=1))

if __name__=='__main__':
    kernel()
    r.install()
    attack()
    panel()
