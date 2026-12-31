from stable import *
from time import process_time
import cleverly.longitudinal.msm as lm
import cleverly.longitudinal.blip as bl
import cleverly.longitudinal.hazard as hz

def gate(g, terms, **kw):
    try:
        base(g,terms,**kw)
        return False
    except DataError:
        try:
            check(g,terms,**kw)
            return True
        except DataError:
            raise kw.get("error",DataError)(f"the working model's terms {list(terms)} are collinear across the "+kw.get('axis','arms')) from None

def factor(t,mass,p):
    g=np.zeros((p,p))
    admission=g.copy()
    for x,h,q,w in t():
        a=x.reshape(-1,p)
        admission+=a.T@(a*h.reshape(-1,1))
        g+=a.T@(a*(w[:,None]*h).reshape(-1,1))
    if not gate(admission/mass,range(p)): return
    d=np.sqrt(g.diagonal()/mass)
    r=np.zeros((0,p))
    for x,h,q,w in t():
        a=x.reshape(-1,p)/d*np.sqrt(w[:,None]*h/mass).reshape(-1,1)
        r=np.linalg.qr(np.vstack((r,a)),mode='r')
    return r*d

def stream(t,mass,n_terms,link,*args,**kw):
    r=factor(t,mass,n_terms)
    if r is None: return old(t,mass,n_terms,link,*args,**kw)
    def coded():
        for x,h,q,w in t():
            yield normalized(x,r),h,q,w
    return back(old(coded,mass,n_terms,link,*args,**kw),r)

def enable():
    patch()
    msm.check_projection_rank=em.check_projection_rank=lm.check_projection_rank=bl.check_projection_rank=gate
    msm.solve_projection_tiles=inf.solve_projection_tiles=stream

if __name__=='__main__':
    start=process_time()
    enable()
    for m,s in [cases['K'],cases['birth'],cases['year'],(45000.13,1),(0,1e-12),(0,1e12)]:
        print('one',m,s,*law(m,s,60000))
        z=np.tile([-1.,1.],30000)
        phi=np.column_stack([np.ones(z.size),m+s*z])
        def t():
            for i in range(0,len(z),997):
                a=slice(i,i+997)
                w=np.ones(len(z[a]))
                yield phi[a,None,:],w[:,None],(.5+.2*z[a])[:,None],w
        b=stream(t,len(z),2,'identity')
        T=np.array([[1,m],[0,s]])
        noise=np.tile([-.1,-.1,.1,.1],15000)
        ic=np.linalg.solve(b.jacobian,(phi*(noise+.5+.2*z-phi@b.beta)[:,None]).T).T@T.T
        print('61',m,s,max(abs(T@b.beta-[.5,.2])),np.max(abs(ic-np.column_stack([noise,z*noise]))),ic.std(0)/np.sqrt(len(z)),b.converged)
    print('CPU',process_time()-start)
