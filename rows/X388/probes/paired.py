from reports import *
import warnings
def check_pair():
    result=[]
    for seed,m in [(405,315),(398,305),(388,305)]:
        d=t.frame([0]).assign(V=m+np.random.default_rng(seed).normal(size=t.N))
        x=t.fit(d,cross_fit=False,n_bootstrap=60,**t.msm(additive=True)).single()
        name=list(x.estimates)[-1]
        e=x.estimates[name]
        y=x.bootstrap.draws[name]
        print(seed,m,x.bootstrap.n_unidentified,e.psi,e.ci,e.bootstrap.ci,np.std(y,ddof=1),flush=True)
        result.append((np.r_[e.psi,e.ci,e.influence_curve],y))
    return result
if __name__=='__main__':
    start=process_time()
    a=check_pair()
    enable()
    b=check_pair()
    for (x,y),(u,v) in zip(a,b):
        print('point, limits and curve bytes',x.tobytes()==u.tobytes(),'survivors',np.isin(y,v).sum(),len(y))
    print('CPU',process_time()-start)
