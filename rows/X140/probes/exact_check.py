"""usage: exact_check.py design seconds seed : every trial scored by both; bits compared"""
import sys; name=sys.argv[1]; LIM=float(sys.argv[2]); seed=int(sys.argv[3]); VAR=len(sys.argv)>4; sys.argv=['x']
from exact_common import *
S=dict(trials=0,differ=0,todays=0,maxiter=0,gap=0.); tm=dict(shipped=0.,exact=0.); T0=time.time()
class Stop(Exception): pass
def position(self,plan,branch,train,terms,move,start,horizon,weights,n_steps):
    if time.time()-T0>LIM: raise Stop
    m=self.mechanisms; m.treatment(branch,train,terms[0]); 
    if (branch,terms[1]) not in m._g2: m._g2[(branch,terms[1])]=m._fit_retention(branch,train,terms[1])
    t=time.perf_counter(); r=orig(self,plan,branch,train,terms,move,start,horizon,weights,n_steps); tm["shipped"]+=time.perf_counter()-t
    t=time.perf_counter(); q=exact(self,plan,branch,train,terms,start,horizon,weights); tm["exact"]+=time.perf_counter()-t
    S["trials"]+=1; S["maxiter"]+=not r.record.converged
    if q is None: S["todays"]+=1
    else:
        bad=not(q[0]==r.risk and q[1]==r.record.converged and q[2]==r.record.n_iter) and not (np.isnan(q[0]) and np.isnan(r.risk)); S["differ"]+=bad
        if bad: S["gap"]=max(S["gap"],abs(q[0]-r.risk))
    return r
C._HazardSelector.position=position
def heavy(seed,n=200,w=4,T=4,copies=True):
    r=np.random.default_rng(5000+seed); W=r.normal(size=(n,w)); W[:,w//2:]=W[:,w//2:]>0; W[:,0]=r.standard_t(1.2,size=n)
    if copies: W[:,2]=W[:,0]+1e-4*r.normal(size=n); W[:,3]=W[:,0]+1e-4*r.normal(size=n)
    lin=np.clip(5.*(np.clip(W[:,0],-5,5)*.5-.4*W[:,1]),-9,9); A=r.binomial(1,expit(lin)); hz=expit(-3+.5*lin/5.-.4*A); c=expit(-3+.4*lin+.2*A)
    ev=np.full(n,T); d=np.zeros(n,int); al=np.ones(n,bool)
    for k in range(1,T+1):
        X=al&(r.random(n)<c)&(k>1); ev[X]=k-1; al&=~X
        E=al&(r.random(n)<hz); ev[E]=k; d[E]=1; al&=~E
    nm=[f"W{i}" for i in range(w)]; df=pd.DataFrame(W,columns=nm); df["time"],df["event"],df["A"]=ev.astype(float),d,A
    return LongitudinalData.from_time_to_event(df,time="time",event="event",treatment="A",baseline=nm)
def get(seed):
    k=name.split(",")
    if k[0]=="heavy": return heavy(seed,T=int(k[1]),copies=k[2]=="1"),int(k[3])
    n,w,T,h=map(int,k[1:5]); mode=k[5]; d=make(n,w,T,h,seed,strong=float(k[6]),mode="" if mode in("plain","nocens") else mode,cens=mode!="nocens")
    if len(k)>7: x=np.random.default_rng(5).lognormal(sigma=float(k[7]),size=d.n); x[:n//10]=0; d=replace(d,weights=x/x.mean())
    return d,h
try:
    while True:
        d,h=get(seed); v=[{},dict(penalty=False),dict(max_iter=1),dict(g_bounds=(1e-6,1.)),dict(cross_fit=2),dict(selection_folds=5)][seed%6] if VAR else ({"penalty":False} if seed%3==2 else {})
        try: fit(d,h,**v); S["fits"]=S.get("fits",0)+1
        except Stop: raise
        except Exception as e: S[str(e)[:60]]=S.get(str(e)[:60],0)+1
        seed+=1
except Stop: pass
print(name,"seeds to",seed,S,"time exact/shipped %.3f"%(tm["exact"]/tm["shipped"]),flush=True)
