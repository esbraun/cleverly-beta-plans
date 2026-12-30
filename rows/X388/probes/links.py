from trial import *
from scipy.special import expit
def solve(kind,m,s):
    z=np.tile([-1.,1.],500)
    w=np.tile([0.,0.,1.,1.,2.,2.,1.,1.],125)
    x=np.column_stack([np.ones(len(z)),m+s*z])
    x[w==0,1]=0.
    eta=.2+.3*z
    if kind=='ratio':
        q=np.column_stack([np.full(len(z),.3),.3*np.exp(eta)])
        return em.EffectModificationSet(('1','x'),x,(0,1),(1,0),'log_ratio').project(q,w)
    q=expit(eta) if kind=='logit' else np.exp(eta)
    h=np.ones_like(w)
    h[w==0]=0
    return msm.solve_projection(x[:,None,:],h[:,None],q[:,None],w,kind)
if __name__=='__main__':
    start=process_time()
    enable()
    for kind in ['ratio','logit','log']:
        for m,s in [(0,1),cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12)]:
            b=solve(kind,m,s)
            print(kind,m,s,b.converged,max(abs(np.array([[1,m],[0,s]])@b.beta-[.2,.3])),b.score)
    print('CPU',process_time()-start)
