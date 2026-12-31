"""X357's law in one-visit form: a policy gives 20% to a level that .3% took (2,000 rows), and a rule that treats a stratum of which 1% are treated. Cells are (row, level): share = the policy's chance, c = policy chance over fitted chance."""
import numpy as np; from reach import scan
def go(kind,n=2000,N=3000):
    r=np.random.default_rng(357); cov=[];f=[];h=[]
    for _ in range(N):
        x=r.binomial(1,.1,n)
        if kind=="level": g=np.array([.6,.397,.003])[None]*np.ones((n,1)); p=np.array([.5,.3,.2])[None]*np.ones((n,1)); Q=np.array([.3,.35,.5])[None]*np.ones((n,1))
        else: a=np.where(x==1,.01,.5); g=np.c_[1-a,a]; p=np.c_[1.-x,1.*x]; Q=np.c_[np.full(n,.3),.3+.3*x]
        K=g.shape[1]; a=(r.random(n)[:,None]>g.cumsum(1)).sum(1); y=r.binomial(1,Q[np.arange(n),a])
        grp=[(a==k)&((x==s) if kind!="level" else True) for k in range(K) for s in ((0,1) if kind!="level" else (0,))]
        q=np.zeros((n,K)); gh=np.zeros((n,K))
        for k in range(K):
            for s in ((0,1) if kind!="level" else (0,)):
                z=(x==s) if kind!="level" else np.ones(n,bool); t=z&(a==k); q[z,k]=y[t].mean() if t.any() else y.mean(); gh[z,k]=max(t.sum(),.5)/z.sum()
        i=np.arange(n); c=p/gh; D=c[i,a]*(y-q[i,a])+(p*q).sum(1); est=(p*q).sum(1).mean(); D=D-D.mean(); se=D.std()/np.sqrt(n); T=(p*Q).sum(1).mean()
        cells=p.ravel()>0; row=np.repeat(i,K)[cells]; own=(np.tile(np.arange(K),n)==a.repeat(K))[cells]
        DD=np.where(own,D[row],0.)  # a row's curve sits on the cell it took
        rr=scan(c.ravel()[cells],gh.ravel()[cells],p.ravel()[cells],q.ravel()[cells],np.concatenate([DD]),1.)
        cov.append(abs(est-T)<=1.96*se); f.append(rr[0]*n/len(DD)*1. if False else rr[0]); h.append(((c[i,a]).sum())**2/(c[i,a]**2).sum())
    cov,f,h=map(np.array,(cov,f,h)); z=f>1; print(kind,"covers",cov.mean().round(3),"fires",z.mean().round(3),"silent",(~z).sum(),cov[~z].mean() if (~z).any() else "-","pooled Kish count",np.median(h).round(0),"median",np.median(f).round(2))
go("level"); go("rule")
