"""Exact conditional means and an independent influence calculation."""
from smallest import *
from time import process_time
def law(m,s,n=1200,solve=msm.solve_projection):
    z=np.tile([-1.,1.],n//2)
    phi=np.column_stack((np.ones(n),m+s*z))
    h=np.ones((n,1))
    tau=.5+.2*z
    check(phi.T@phi/n,('1','V'))
    b=solve(phi[:,None,:],h,tau[:,None],h[:,0])
    # Independent symmetric residual of size .1 on every atom
    noise=np.tile([-.1,-.1,.1,.1],n//4)
    curve=np.linalg.solve(b.jacobian,(phi*(noise+tau-phi@b.beta)[:,None]).T).T
    truth=np.column_stack([noise,z*noise])
    T=np.array([[1,m],[0,s]])
    return np.max(abs(T@b.beta-[.5,.2])),np.max(abs(curve@T.T-truth)),b.score,b.converged
if __name__=='__main__':
    start=process_time()
    for n in [1200,60000]:
        for m,s in [(0,1),cases['K'],cases['birth'],cases['year'],(0,1e-12),(0,1e12),(45000.13,1)]:
            print(n,m,s,*law(m,s,n))
    print('CPU seconds',process_time()-start)
