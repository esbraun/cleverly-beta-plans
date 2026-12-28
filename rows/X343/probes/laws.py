import sys; sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from sim import *
import time, sim
def ols(X,m,w): return np.linalg.solve((X*w[:,None]).T@X,(X*w[:,None]).T@m)
def law(name,seed):
    r=np.random.default_rng(seed); n=600; k=12; link='identity'; q=(0,2); nf=1
    a=r.binomial(1,.5,n)*1.; a2=r.binomial(1,.5,n)*1.; x=r.normal(size=n); v=np.zeros(n); v[:k]=1
    d=a*a2  # both nodes on
    base=name.split('-')[0]
    import re
    mm=re.match(r'(.*?)@(\d+)$',base)
    if mm: base=mm.group(1); k=int(mm.group(2)); v[:k]=1
    if name.endswith('-cv'): nf=5
    u=r.uniform(0,2,n)
    if base in('plain','cont'):
        f=dict(V=v,X=x,A=a,A2=a2,Y=r.binomial(1,np.where(v==1,.1,.5))*u); mods=('V','X')
        c=base=='cont'
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]+([m['X']] if c else [])
        terms=('1','d','v')+(('x',) if c else ()); p=len(terms)
        C=np.eye(p)[[1,2]]; T=[0,-.4]
    elif base=='k40':
        v[:40]=1
        f=dict(V=v,X=x,A=a,A2=a2,Y=r.binomial(1,np.where(v==1,.05,.5))*u); mods=('V','X')
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]; terms=('1','d','v'); C=np.eye(3)[[1,2]]; T=[0,-.45]
    elif base=='eff':
        # large regimen effect, none in the group
        f=dict(V=v,X=x,A=a,A2=a2,Y=r.binomial(1,np.where(v==1,.1,.3+.5*(a+a2)/2))*u); mods=('V','X')
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]; terms=('1','d','v'); C=np.eye(3)[[1,2]]
        X=np.array([[1,0,0],[1,1,0],[1,0,1],[1,1,1.]]); T=ols(X,np.array([.3,.8,.1,.1]),np.array([.98,.98,.02,.02]))[[1,2]]
    elif base in('dose02','dose1','dose1c'):
        hi=.02 if base=='dose02' else .1
        v=r.uniform(0,hi,n); v[:k]=r.uniform(.9,1,k)
        pr=(.3-.2*v) if base!='dose1c' else (.6-.5*v)
        f=dict(V=v,X=x,A=a,A2=a2,Y=r.binomial(1,pr)*u); mods=('V','X')
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]; terms=('1','d','v'); C=np.eye(3)[[1,2]]; T=[0,-.2 if base!='dose1c' else -.5]
    elif base in('mods','mods2'):
        n2=n; pb=.05 if base=='mods' else .1
        b=[r.binomial(1,q_,n)*1. for q_ in(.5,.3,.1)]
        f=dict(B1=b[0],B2=b[1],B3=b[2],A=a,A2=a2,Y=r.binomial(1,pb,n)*u); mods=('B1','B2','B3')
        cols=lambda s,m:[np.ones(n),np.full(n,s)]+[m[z] for z in mods]+[s*m[z] for z in mods]
        terms=('1','d','b1','b2','b3','db1','db2','db3')
        C=np.array([[0,1,0,0,0,.5,.3,.1],[1,0,.5,.3,.1,0,0,0],[0,0,0,0,1,0,0,0],[0,0,0,0,0,0,0,1.],[0,1,0,0,0,0,0,0]]); T=[0,pb,0,0,0]
    elif base=='score':
        q=(1,5); y=r.integers(1,6,n)*1.; y[:k]=np.where(r.binomial(1,.9,k)==1,5,r.integers(1,5,k))
        f=dict(V=v,X=x,A=a,A2=a2,Y=y); mods=('V','X')
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]; terms=('1','d','v'); C=np.eye(3)[[1,2]]; T=[0,.9*5+.1*2.5-3]
    elif base=='score4':
        q=(1,5); y=r.integers(1,6,n)*1.; y[:k]=np.where(r.binomial(1,.9,k)==1,4,r.integers(1,6,k))
        f=dict(V=v,X=x,A=a,A2=a2,Y=y); mods=('V','X')
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]; terms=('1','d','v'); C=np.eye(3)[[1,2]]; T=[0,.9*4+.1*3-3]
    elif base.startswith('conf'):
        _,bb,rk,nn=base.split('_'); bb=float(bb); rk=float(rk); n=int(nn); q=None; ex=lambda z:1/(1+np.exp(-z))
        x=r.normal(size=n); L_=.5*x+r.normal(size=n); a=r.binomial(1,ex(bb*x))*1.; a2=r.binomial(1,ex(bb*L_+bb*(a-.5)))*1.; v=r.binomial(1,.5,n)*1.
        y=r.binomial(1,np.minimum(rk*np.exp(.5*L_),1))*1.
        f=dict(V=v,X=x,L=L_,A=a,A2=a2,Y=y); mods=('V','X'); C=np.eye(3)[[1,2]]; T=[0,0]
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]; terms=('1','d','v')
    elif base=='dint':
        q=None; v=r.uniform(0,.02,n); v[:k]=r.uniform(.9,1,k)
        f=dict(V=v,X=x,A=a,A2=a2,Y=r.binomial(1,.35-.25*v)*1.); mods=('V','X')
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V'],s*m['V']]; terms=('1','d','v','dv'); C=np.eye(4)[[2,3]]; T=[-.25,0]
    elif base.startswith('big'):
        q=None; pl=.3-.25*0; v=r.uniform(0,.02,n); v[:k]=r.uniform(.9,1,k)
        f=dict(V=v,X=x,A=a,A2=a2,Y=r.binomial(1,.3-.27*v)*1.); mods=('V','X')
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]; terms=('1','d','v'); C=np.eye(3)[[1,2]]; T=[0,-.27]
    elif base=='slope':
        q=None; n=1000; x=r.normal(size=n); a=r.binomial(1,.5,n)*1.; a2=r.binomial(1,.5,n)*1.
        f=dict(X=x,A=a,A2=a2,Y=r.binomial(1,.02,n)*1.); mods=('X',)
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['X']]; terms=('1','d','x'); C=np.eye(3)[[1,2]]; T=[0,0]
    elif base.startswith('many'):
        _,nn,K_,pv,rk=base.split('_'); n=int(nn); K_=int(K_); q=None; a=r.binomial(1,.5,n)*1.; a2=r.binomial(1,.5,n)*1.
        B=r.binomial(1,float(pv),(n,K_))*1.; f={'B%d'%z:B[:,z] for z in range(K_)}; mods=tuple(f); f.update(A=a,A2=a2,Y=r.binomial(1,float(rk),n)*1.)
        cols=lambda s,m:[np.ones(n),np.full(n,s)]+[m[z] for z in mods]; terms=('1','d')+tuple(z.lower() for z in mods); C=np.eye(K_+2)[[1,2]]; T=[0,0]
    elif base.startswith('zero'):
        _,nn,pv,rk=base.split('_'); n=int(nn); a=r.binomial(1,.5,n)*1.; a2=r.binomial(1,.5,n)*1.; u=r.uniform(0,2,n); x=r.normal(size=n); v=np.zeros(n); v[:int(n*float(pv))]=1
        f=dict(V=v,X=x,A=a,A2=a2,Y=r.binomial(1,np.where(v==1,float(rk),.3))*u); mods=('V','X')
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]; terms=('1','d','v'); C=np.eye(3)[[1,2]]; T=[0,float(rk)-.3]
    elif base.startswith('heavy'):
        # lognormal modifier; normal outcome (heavyn) or a yes/no one with risk .3 (heavyb), .05 (heavyr)
        q=None; x=np.exp(r.normal(size=n)*(1.5 if base.endswith('2') else 1.)); kd=base[5]
        y=.5+.1*r.normal(size=n) if kd=='n' else r.binomial(1,.3 if kd=='b' else .05,n)*1.
        if kd=='n': q=(0,1); y=y.clip(0,1)
        f=dict(X=x,A=a,A2=a2,Y=y); mods=('X',)
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['X']]; terms=('1','d','x'); C=np.eye(3)[[1,2]]; T=[0,0]
    elif base=='logmid':
        link='log'; q=(0,4); y=r.poisson(1,n).clip(0,4)*1.; 
        y[:k]=np.where(r.binomial(1,.9,k)==1,2,0.)
        mu=np.mean(np.random.default_rng(1).poisson(1,10**6).clip(0,4))
        f=dict(V=v,X=x,A=a,A2=a2,Y=y); mods=('V','X')
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]; terms=('1','d','v'); C=np.eye(3)[[1,2]]; T=[0,np.log(1.8/mu)]
    elif base=='nomain':
        # v enters only through v*x
        f=dict(V=v,X=x,A=a,A2=a2,Y=r.binomial(1,np.where(v==1,.1,.5))*u); mods=('V','X')
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['X'],m['V']*m['X']]; terms=('1','d','x','vx'); C=np.eye(4)[[1,3]]; T=[0,0]
    elif base in('bdose','bdoselog','low'):
        hi=.02; v=r.uniform(0,hi,n); v[:k]=r.uniform(.9,1,k); q=None
        f=dict(V=v,X=x,A=a,A2=a2,Y=r.binomial(1,.3-(.25 if base=='low' else .2)*v)*1.); mods=('V','X')
        T=[0,-.25 if base=='low' else -.2]
        if base=='bdoselog': link='logit'; T=[0,np.nan]
        if base=='bdoselog':
            lo=np.log(.3/.7); f['Y']=r.binomial(1,1/(1+np.exp(-(lo-1.3*v))))*1.; T=[0,-1.3]
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]; terms=('1','d','v'); C=np.eye(3)[[1,2]]
    elif base in('sat','bsat'):
        pb=.05; b=[r.binomial(1,q_,n)*1. for q_ in(.5,.3)]
        f=dict(B1=b[0],B2=b[1],A=a,A2=a2,Y=r.binomial(1,pb,n)*(u if base=='sat' else 1.)); mods=('B1','B2')
        if base=='bsat': q=None
        cols=lambda s,m:[z*g for z in (np.ones(n),m['B1'],m['B2'],m['B1']*m['B2']) for g in (1-s,s)]
        terms=tuple('c%d%s'%(j,g) for j in range(4) for g in 'na')
        w=[1,.5,.3,.15]; T=[0,pb]; C=np.array([[z*g for z in w for g in(-1,1)],[z*g for z in w for g in(1,0)]])
        if base=='bsat': T=[0,pb]
        else: T=[0,pb]
    elif base=='bmods':
        b=[r.binomial(1,q_,n)*1. for q_ in(.5,.3,.1)]; q=None
        f=dict(B1=b[0],B2=b[1],B3=b[2],A=a,A2=a2,Y=r.binomial(1,.05,n)*1.); mods=('B1','B2','B3')
        cols=lambda s,m:[np.ones(n),np.full(n,s)]+[m[z] for z in mods]+[s*m[z] for z in mods]
        terms=('1','d','b1','b2','b3','db1','db2','db3')
        C=np.array([[0,1,0,0,0,.5,.3,.1],[1,0,.5,.3,.1,0,0,0]]); T=[0,.05]
    elif base=='bin':
        f=dict(V=v,X=x,A=a,A2=a2,Y=r.binomial(1,np.where(v==1,.1,.5))*1.); mods=('V','X'); q=None
        cols=lambda s,m:[np.ones(n),np.full(n,s),m['V']]; terms=('1','d','v'); C=np.eye(3)[[1,2]]; T=[0,-.4]
    f=pd.DataFrame(f)
    import sim; sim.CL=None
    if name.endswith('-wt'): f['WT']=np.exp(.5*r.normal(size=n))
    if name.endswith('-cl'): f['ID']=np.arange(n)//2; sim.CL=np.arange(n)//2
    kw={}
    if base=='bin': kw['learner']=lambda: LogisticRegression(C=1e6)
    try: 
        if base=='bin':
            from cleverly.learners import GLM
            kw['learner']=LinearRegression
        import sim; sim.SC=(q[1]-q[0]) if q else 1.
        res=fit(f,cols,terms,link,mods,q,nf,**kw)
        if 'V' in f and 'A2' in f:
            z=f[(f.V>.5)&(f.A==f.A2)]; q_=z.V.quantile(.25); hi_=z[z.V>=q_]
            C1=dict(const=np.ptp(z.Y)==0,top=np.ptp(hi_.Y)==0)
        else: C1={}
        return [dict(law=name,coef=i,seed=seed,**C1,**o) for i,o in enumerate(summ(res,C,T))]
    except Exception as e: return [dict(law=name,coef=-1,seed=seed,err=type(e).__name__+str(e)[:150])]
ALL=len(sys.argv)>4
def show(t):
    rows=[]
    for (l,c),d in t.groupby(['law','coef']):
        sh=d[d.shown.astype(bool)]; cv=sh['cov'].astype(float)
        q=lambda m: f"{int(m.sum())}:{cv[m].mean():.3f}" if m.any() else '0'
        r=dict(law=l,coef=c,n=len(d),shown=q(sh.se>-1),rev1W=q((sh.s2>.1)|(sh.e2<.5)))
        for k in sim.CUTS: r['W%g'%k]=q(sh['c%g'%k]>.1)
        for k in sim.CUTS: r['K%g'%k]=q(~(sh['c%g'%k]>.1))
        rows.append(r)
    pd.set_option('display.width',260); pd.set_option('display.max_columns',30); print(pd.DataFrame(rows).to_string(index=False))
if __name__=='__main__':
    names=sys.argv[2].split(','); N=int(sys.argv[1])
    t0=time.time()
    out=Parallel(4)(delayed(law)(nm,s) for nm in names for s in range(N))
    t=pd.DataFrame(sum(out,[])); t.to_pickle('%s.pkl'%sys.argv[3])
    if 'err' in t: print(t.err.value_counts().head())
    t=t[t.coef>=0]
    print('time',time.time()-t0)

    show(t)
