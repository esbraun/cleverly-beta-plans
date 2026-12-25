"""Absolute gap between the reduced (B1, B2; shipped mechanism fits) and shipped risk, and the contender share of absolute bands.
usage: gapabs.py n w T h seed strong mode weights seconds"""
import sys; a=sys.argv; n,w,T,h,seed=map(int,a[1:6]); strong=float(a[6]); mode=a[7]; wt=a[8]; LIM=float(a[9]); sys.argv=['x']
from rule_common import *
BS=(1e-4,1e-5,1e-6,1e-7); cnt=np.zeros(4,int); S=dict(passes=0,trials=0,nonconv=0); G=[0.,0.]; T0=time.time(); tm=[0.,0.]
class Stop(Exception): pass
d=make(n,w,T,h,seed,strong=strong,mode="" if mode in("plain","nocens") else mode,cens=mode!="nocens")
if wt!="1":
    r=np.random.default_rng(5); x=r.lognormal(sigma=float(wt),size=d.n); x[:n//10]=0; d=replace(d,weights=x/x.mean())
def path(self,plan,horizon,branch,train,visit=None):
    W=self.data.weights*(1. if train is None else train.astype(float)); acc=[]; rem=[m for p in self.pools for m in p]; start=self.start; steps=0; st=False
    def terms(mv):
        c=(set(),set()); [c[0 if x=="g1" else 1].add(b) for x,b in mv]; return self._ordered(0,c[0]),self._ordered(1,c[1])
    pos=orig(self,plan,branch,train,terms([]),None,start,horizon,W,0); cur=pos.risk
    while rem:
        q=[];sh=[]
        for mv in rem:
            if time.time()-T0>LIM: raise Stop
            tt=terms(acc+[mv]); self.mechanisms.treatment(branch,train,tt[0])
            if (branch,tt[1]) not in self.mechanisms._g2: self.mechanisms._g2[(branch,tt[1])]=self.mechanisms._fit_retention(branch,train,tt[1])
            t=time.perf_counter(); r,cv,_=fast(self,plan,branch,train,tt,start,horizon,W,parts); tm[0]+=time.perf_counter()-t
            t=time.perf_counter(); s=orig(self,plan,branch,train,tt,mv,start,horizon,W,steps); tm[1]+=time.perf_counter()-t
            G[0]=max(G[0],abs(r-s.risk)); G[1]=max(G[1],abs(r-s.risk)/abs(s.risk)); S["nonconv"]+=not cv; q.append(r); sh.append(s if not sh or s.risk<best.risk else None); best=s if sh[-1] is s else best
        q=np.array(q); cnt[:]+=[(q<=q.min()+b).sum() for b in BS]; S["trials"]+=len(q); S["passes"]+=1
        b=[i for i,s in enumerate(sh) if s is best][0]; new=best
        if not new.risk<cur and not st: st=True; steps+=1; start=pos.state; continue
        st=False; acc.append(rem.pop(b)); pos=new; cur=new.risk
C._HazardSelector.path=path
C._HazardSelector.cross_validate=lambda self,plan,hh:(self.path(plan,hh,"cv1",self.selection.assignment!=0) if CV else self.path(plan,hh,"full",None),1/0)
CV=len(a)>10
try: SurvivalCTMLE({"a1":1,"a0":0},reference="a0",outcome_learner=LogisticRegression(),horizons=[h],selection_folds=2,random_state=0).fit(d)
except (Stop,ZeroDivisionError): pass
print(*a[1:9],"CV" if CV else "",S,"absgap %.1e relgap %.1e"%tuple(G),"share",dict(zip(BS,np.round(cnt/max(1,S["trials"]),2))),"kernel ratio %.2f"%(tm[0]/max(1e-9,tm[1])),flush=True)
