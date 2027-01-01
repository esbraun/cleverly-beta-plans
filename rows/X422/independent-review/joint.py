import sys; sys.path[:0]=[__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','probes')]
import numpy as np, screen as s
raw=s.solve_bounded_mechanism
CAP=1000
def solve(t,w,i,g,bounds,joint):
    g=np.clip(g,*bounds); m=(i>0)&(w>0); wt=w[m]**.5
    for r in range(CAP+1):
        x=np.c_[np.ones(len(g)),g]; q=x@np.linalg.lstsq(x[m]*wt[:,None],t[m]*wt,rcond=None)[0]
        h=np.c_[1/g,q/g] if joint else (q/g)[:,None]
        sc=(abs((w*(i-g))@h)/np.maximum(1e-300,w@abs(h))).max()
        if sc<=1e-10 or r==CAP: break
        g=raw(i,g,h/np.average(abs(h),axis=0,weights=w),w,bounds=bounds).propensity
    b=np.average(i*t/g,weights=w); ic=w/w.mean()*(i*t/g-(q/g)*(i-g)-b)
    return b,ic,r,sc
def fit(d,w,keys,k,c=0.):
    y=d.Y.to_numpy(float)+c; ok=np.isfinite(y); m=np.average(y[ok],weights=w[ok]) if k=='C' else 0.; t=np.where(ok,y-m,0.)
    e=0;ic=0;R=0;S=0
    for sign,i,g,bd in keys:
        b,u,r,sc=solve(t,w,i,g,bd,k=='J'); e+=sign*(b+m); ic=ic+sign*u; R=max(R,r); S=max(S,sc)
    if 'cluster' in d:
        import pandas as pd; ic=np.bincount(pd.factorize(d.cluster)[0],weights=ic)
    return e,ic.std(ddof=1)*len(ic)**.5/len(d),R,S
part,of=int(sys.argv[1]),int(sys.argv[2])
if __name__=='__main__':
  for index,name in enumerate(s.designs,1):
    if index%of!=part: continue
    R=list(range(1,33))+(list(range(101,229)) if name in('cn','200-2-d') else [])
    o={k:[] for k in 'BCJ'}; miss={k:[] for k in 'BCJ'}; sh=dict.fromkeys('BCJ',0.)
    for j in R:
        d,tr,p=s.sample(name,7422937180000+10000*index+j); w,keys=s.inputs(name,d,p)
        for k in o:
            try: r=fit(d,w,keys,k)
            except Exception as x: miss[k].append((j,repr(x)[:50])); continue
            o[k].append((r[0]-tr,r[1],r[2]))
            if r[3]>1e-10: miss[k].append((j,float('%.1e'%r[3]),float('%.3f'%min(min(q[2].min(),1-q[2].max()) for q in keys))))
            if j<=8:
                r2=fit(d,w,keys,k,7.); sh[k]=max(sh[k],abs(r2[0]-r[0]-(7 if name in('vl0','vl1','m','c_l3','cn','rm') else 0))/r[1])
    print(name,len(R))
    for k in o:
        a=np.array(o[k]); print('  ',k,'rmse %.5f se/sd %.3f median rounds %d >20 %d shift/SE %.1e'%(np.sqrt((a[:,0]**2).mean()),a[:,1].mean()/a[:,0].std(ddof=1),np.median(a[:,2]),(a[:,2]>20).sum(),sh[k]),'miss',miss[k],flush=True)
