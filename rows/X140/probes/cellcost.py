"""Full-branch path of one arm at an acceptance size, driven by the reduced score, the winner shipped: contender share of
absolute bands, and the time split. Shipped time of a pass = the winner's shipped time x its trials.
usage: cellcost.py n w h strong mode seconds"""
import sys; a=sys.argv; n,w,h=map(int,a[1:4]); strong=float(a[4]); mode=a[5]; LIM=float(a[6]); sys.argv=['x']
from rule_common import *
BS=(1e-4,1e-5,1e-6); cnt=np.zeros(3,int); S=dict(paths=0,passes=0,trials=0,contenders=0); tm=dict(newton=0.,reduced=0.,shipped_all=0.,shipped_contenders=0.); gap=0.; T0=time.time()
class Stop(Exception): pass
d=make(n,w,20,h,1,strong=strong,mode="" if mode in("plain","nocens") else mode,cens=mode!="nocens")
def path(self,plan,horizon,branch,train,visit=None):
    global gap
    W=self.data.weights*(1. if train is None else train.astype(float)); acc=[]; rem=[m for p in self.pools for m in p]; start=self.start; steps=0; st=False; m=self.mechanisms
    def terms(mv):
        c=(set(),set()); [c[0 if x=="g1" else 1].add(b) for x,b in mv]; return self._ordered(0,c[0]),self._ordered(1,c[1])
    def ship(tt,mv):
        t=time.perf_counter(); r=orig(self,plan,branch,train,tt,mv,start,horizon,W,steps); return r,time.perf_counter()-t
    pos,_=ship(terms([]),None); cur=pos.risk
    while rem:
        q=[];cvs=[];no=[]
        for mv in rem:
            if time.time()-T0>LIM: raise Stop
            tt=terms(acc+[mv]); t=time.perf_counter(); m.treatment(branch,train,tt[0])
            if (branch,tt[1]) not in m._g2: m._g2[(branch,tt[1])]=m._fit_retention(branch,train,tt[1])
            t2=time.perf_counter(); tm["newton"]+=t2-t; r,cv,_=fast(self,plan,branch,train,tt,start,horizon,W,parts); tm["reduced"]+=time.perf_counter()-t2; q.append(r); cvs.append(cv)
            k=0 if mv[0]=="g1" else 1; f=(m._g1 if k==0 else m._g2)[(branch,tt[k])]; at=tt[k].index(mv[1])
            no.append(len(tt[0])>1 and all(not p[1].active[1+at] for p in f.parts) if k==0 else all(p[2] is None or not p[2].active[len(p[3])+at] for p in f.parts))
        q=np.array(q); cvs=np.array(cvs); no=np.array(no); cnt[:]+=[((q<=q.min()+b)|~cvs).sum() for b in BS]
        c=((q<=q.min()+BS[0])|~cvs); k=int((c&~no).sum())+int((c&no).any()); S["contenders"]+=k; S["trials"]+=len(q); S["passes"]+=1
        b=int(np.argmin(q)); new,dt=ship(terms(acc+[rem[b]]),rem[b]); gap=max(gap,abs(new.risk-q[b])); tm["shipped_all"]+=dt*len(q); tm["shipped_contenders"]+=dt*k
        if not new.risk<cur and not st: st=True; steps+=1; start=pos.state; continue
        st=False; acc.append(rem.pop(b)); pos=new; cur=new.risk
    S["paths"]+=1
C._HazardSelector.path=path
C._HazardSelector.cross_validate=lambda self,plan,hh:(self.path(plan,hh,"full",None),1/0)
try: SurvivalCTMLE({"a1":1,"a0":0},reference="a0",outcome_learner=LogisticRegression(),horizons=[h],selection_folds=2,random_state=0).fit(d)
except (Stop,ZeroDivisionError): pass
base=tm["newton"]+tm["shipped_all"]; new=[f*tm["newton"]+tm["reduced"]+tm["shipped_contenders"] for f in (.62,.79,1.)]
print(*a[1:6],S,{k:round(v,1) for k,v in tm.items()},"share",dict(zip(BS,np.round(cnt/max(1,S["trials"]),3))),"winner gap %.1e"%gap,"wall ratio at Newton x0.62, x0.79, x1:",*("%.2f"%(x/base) for x in new),flush=True)
