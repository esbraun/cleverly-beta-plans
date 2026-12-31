import numpy as np
from scipy.special import expit
from scipy.optimize import root
from cleverly.learners import parametric as p
from threadpoolctl import threadpool_info
print([(i.get('architecture'),i['num_threads']) for i in threadpool_info()])
for c,s in [(-4,.1),(-7,.3),(-7,.1),(-9,.1)]:
    bad=0
    errors=[]
    for seed in range(20):
        g=np.random.default_rng(seed)
        x=g.normal(size=400)
        z=p.ParametricMechanism().design_matrix(expit(c+s*x))
        v=z[:,1]
        a=g.binomial(1,expit(x))
        w=np.ones(len(x))
        try: p.logistic_newton(z,a,w,label='raw')
        except p.DataError: bad+=1
        u=(v-v.mean())/v.std()
        B=np.vander(u,4,increasing=True)
        # Oracle knows location, spread and true log odds on the unclipped law.
        T=np.vander((v-c)/s,4,increasing=True)
        Q,R=np.linalg.qr(T)
        sol=root(lambda b: Q.T@(a-expit(Q@b)),Q.T@x,tol=1e-12)
        assert max(abs(sol.fun))<1e-12
        planted=expit(T@np.array([.2,1.,-.17,.03]))
        out=[]
        for y,truth in [(a,expit(Q@sol.x)),(planted,planted)]:
            b,d=p.logistic_newton(B,y,w,label='retry')
            h,e=p.logistic_newton(T,y,w,label='oracle')
            out.extend([max(abs(expit(B@b)-truth)),max(abs(expit(T@h)-truth))])
        errors.append(out)
    print(c,s,bad,'retry and oracle errors, sample then planted',np.max(errors,axis=0))
    assert np.max(errors)<1e-10
