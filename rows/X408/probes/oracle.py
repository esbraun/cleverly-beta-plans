"""Development. IID (W,A), conditional on full by rejection. Sufficient counts
for the saturated Wald diagnostic of evidence/pilot.py. Columns t1P,t1Q,t2P,t2Q,S."""
from time import process_time
import numpy as np
start=process_time()
# statistic per outcome, differences taken against A=0
V=np.array([[1,1,1,1,0],[2,2,1,1,0],[1,.9,1,.9,0],[1,0,1,0,0]]).T
print("n h share dm tried full narrow_R_loss T R weighted P dT dR oracle_withhold(T R weighted P dT dR)")
for n in (100,600,2000):
 for h in (.2,.7):
  for s in (.5,.1):
   for dm in (1,3):
    g=np.random.default_rng([408007,n,int(h*10),int(s*10),dm])
    def prob(a,b):
        return np.array([a*s,a*(1-s),(1-a-b)*s,(1-a-b)*(1-s),b])
    p,q=prob(h,2*dm/n),prob(.1,.72)
    draws=[]; used=tried=0
    while used<3000:
        x=g.multinomial(n,np.r_[p,q,q,p]/4,2048).reshape(-1,4,5)
        ids=np.flatnonzero(x[:,[0,3],4].sum(1)==0)[:3000-used]
        draws.append(x[ids]); used+=len(ids)
        tried+=ids[-1]+1 if used==3000 else len(x)
    x=np.concatenate(draws)
    # centred empirical variance = between-W variance plus within-arm terms
    count=x.sum(2)
    assert count.min()>0
    mass=count.reshape(-1,2,2).sum(2)/n
    mu=(x@V)/count[:,:,None]
    var=(x@(V*V))/count[:,:,None]-mu**2
    out=[]
    for diff in (False,True):
        m=mu[:,[0,3]] if not diff else np.stack([mu[:,0]*0,mu[:,3]-mu[:,2]],1)
        L=(mass[:,:,None]*m).sum(1)
        z=var/count[:,:,None]
        within=(mass[:,:,None]**2*z[:,[0,3]]).sum(1) if not diff else mass[:,1,None]**2*(z[:,3]+z[:,2])
        se=np.sqrt(np.maximum(0,within+(mass[:,:,None]*(m-L[:,None])**2).sum(1)/n))
        truth=(p if not diff else (p-q)/2)@V
        out.extend((abs(L-truth)<=1.959963984540054*se+1e-15).T[:2 if diff else 4])
    f=x[:,0]+x[:,3]
    # same cause observed at two times
    flat=~((f[:,:2]>0)&(f[:,2:4]>0)).any(1)
    assert (x[:,2,4]>0).all() and (f[:,2:4].sum(1)>0).all()
    print('one cause, R covered lost',((f[:,:2]+f[:,2:4]).min(1)==0).sum(),(flat & out[1]).sum())
    # Independent span decision including controls with observed survival.
    def span(count,values):
        z=np.where(count>0,values,np.nan)
        return np.nanmax(z,1)-np.nanmin(z,1),np.maximum(0,np.nanmin(z,1))
    removed=[]
    for j in (0,1,2,3,0,1):
        w,gap=span(f,V[:,j])
        if len(removed)>=4:
            w=np.maximum(w,span(x[:,0]+x[:,2],V[:,j])[0])
        removed.append(w<(1-1e-6)*gap)
    assert removed[0].all() and removed[2].all()
    assert not any(removed[j].any() for j in (1,4,5))
    print("span count and covered",*np.sum(removed,1),*np.sum(np.array(removed)&out,1))
    print(n,h,s,dm,tried,used,flat.sum(),*np.sum(out,1),*np.sum(~np.array(out),1),flush=True)
print("cpu",process_time()-start)
