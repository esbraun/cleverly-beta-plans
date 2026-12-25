"""The decision rule of X140 plan rev 3 beside the shipped search: shipped mechanism fits, reduced build and solve (B1, B2),
an absolute contender band, shared no-op scores. Every trial is also scored by the shipped code, to measure the gap.
usage: rule3.py design seconds first_seed [band]"""
import sys
from rule_common import *
name=sys.argv[1]; LIM=float(sys.argv[2]); S0=int(sys.argv[3]); BAND=float(sys.argv[4]) if len(sys.argv)>4 else 1e-4; CHECK=BAND/10
def data_of(name,seed,n=300,w=3,T=3):
    if name in ("plain","strong6","onehot","scaled","leak","nocens"):
        return make(n,w,T,2,seed,strong=6. if name=="strong6" else 1.,mode=name if name in("onehot","scaled","leak") else "",cens=name!="nocens")
    rng=np.random.default_rng(1000+seed); W=rng.normal(size=(n,w)); W[:,1]=W[:,1]>0
    if name=="f32": W[:,2]=np.float32(1.8*W[:,0]+32)
    if name=="noise8": W[:,2]=W[:,0]+1e-8*rng.normal(size=n)
    if name=="shares": P_=rng.dirichlet(np.ones(3),size=n); W=np.float32(P_).astype(float)
    if name=="rare": W[:,2]=np.arange(n)%150==0
    if name=="sum": W[:,2]=W[:,0]+W[:,1]
    lin=np.clip(W@np.r_[.5,-.4,0.],-6,6); A=rng.binomial(1,expit(lin)); hz=expit(-3+.5*lin-.4*A); c=expit(-3.5+.4*lin+.2*A)
    ev=np.full(n,T); d=np.zeros(n,int); al=np.ones(n,bool)
    for k in range(1,T+1):
        X=al&(rng.random(n)<c)&(k>1); ev[X]=k-1; al&=~X
        E=al&(rng.random(n)<hz); ev[E]=k; d[E]=1; al&=~E
    C_=[f"W{i}" for i in range(w)]; df=pd.DataFrame(W,columns=C_); df["time"]=ev.astype(float); df["event"]=d; df["A"]=A
    return LongitudinalData.from_time_to_event(df,time="time",event="event",treatment="A",baseline=C_)
book={}; tot=dict(passes=0,trials=0,shipped=0,noops=0,gap=0.,rescored=0,wrong_by_reduced=0,ties=0,shared_differs=0)
rule0=C.greedy_rule
def position(self,plan,branch,train,terms,move,start,horizon,weights,n_steps):
    r=orig(self,plan,branch,train,terms,move,start,horizon,weights,n_steps); m=self.mechanisms
    if ((self.base[plan.label].observed==self.arm(plan))&(weights>0)).any(): q,cv,_=fast(self,plan,branch,train,terms,start,horizon,weights,parts)
    else: q,cv=np.nan,False
    noop=False
    if move is not None:
        k=0 if move[0]=="g1" else 1; f=(m._g1 if k==0 else m._g2)[(branch,terms[k])]; at=terms[k].index(move[1])
        if k==0: noop=len(terms[0])>1 and all(not p[1].active[1+at] for p in f.parts)
        else: noop=all(p[2] is None or not p[2].active[len(p[3])+at] for p in f.parts)
    book["last"]=(float(q),bool(cv),noop); return r
def rule(pools,score):
    rem=[m for p in pools for m in p]; acc=[]; path=[(None,0)]; cur=C._finite(score((),None,0)); steps=0; st=False
    while rem:
        ship=[]; red=[]
        for mv in rem: ship.append(C._finite(score(tuple(acc),mv,steps))); red.append(book["last"])
        q=np.array([b[0] for b in red]); fin=q[np.isfinite(q)]; lo=fin.min() if fin.size else np.inf
        cont=np.array([not np.isfinite(b[0]) or not b[1] or b[0]<=lo+BAND for b in red])
        no=[i for i,b in enumerate(red) if b[2]]; first=next((i for i in no if cont[i]),None)
        val=[ship[first] if (c and b[2]) else (s if c else b[0]) for s,b,c in zip(ship,red,cont)]
        tot["shared_differs"]+=sum(ship[i]!=ship[first] for i in no if first is not None and cont[i])
        if any(c and np.isfinite(b[0]) and not abs(v-b[0])<=CHECK for v,b,c in zip(val,red,cont)): val=list(ship); cont[:]=True; tot["rescored"]+=1
        tot["gap"]=max([tot["gap"],*[abs(s-b[0]) for s,b in zip(ship,red) if b[1] and np.isfinite(s) and np.isfinite(b[0])]])
        tot["noops"]+=len(no); tot["shipped"]+=int(cont.sum())-max(0,sum(cont[i] for i in no)-1); tot["passes"]+=1; tot["trials"]+=len(rem)
        tot["ties"]+=any(s==cur for s in ship)
        b=int(np.argmin(val)); tot["wrong_by_reduced"]+=b!=int(np.argmin(np.where(np.isfinite(q),q,np.inf)))
        if not val[b]<cur and not st: steps+=1; st=True; continue
        st=False; mv=rem.pop(b); acc.append(mv); path.append((mv,steps)); cur=val[b]
    return path
bad=done=0; t=time.time(); seed=S0
while time.time()-t<LIM:
    d=data_of(name,seed); kw={"penalty":seed%3!=2}
    C._HazardSelector.position=orig; C.greedy_rule=rule0; r0=fit(d,2,**kw); parts.clear(); last.clear()
    C._HazardSelector.position=position; C.greedy_rule=rule
    if not kw["penalty"]: C.source_penalty,keep=(lambda *a,**k:0.),C.source_penalty
    r1=fit(d,2,**kw)
    if not kw["penalty"]: C.source_penalty=keep
    a,b=r0.to_frame().select_dtypes("number"),r1.to_frame().select_dtypes("number")
    bad+=not(a.equals(b) and all(r0.selection[k].moves==r1.selection[k].moves and r0.selection[k].n_steps==r1.selection[k].n_steps for k in r0.selection)); done+=1; seed+=1
print(name,"fits",done,"differ",bad,{k:(float(f"{v:.2g}") if isinstance(v,float) else v) for k,v in tot.items()},flush=True)
