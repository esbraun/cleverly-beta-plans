"""Rev 2 decision rule of X140 part B: rank a pass by the reduced warm score, decide on shipped scores.
usage: decide.py design seeds [band]"""
import sys
from rule_common import *
name=sys.argv[1]; S=int(sys.argv[2]); BAND=float(sys.argv[3]) if len(sys.argv)>3 else 1e-6
D=dict(plain={},strong3=dict(strong=3.),strong6=dict(strong=6.),onehot=dict(mode="onehot"),scaled=dict(mode="scaled"),nocens=dict(cens=False),leak=dict(mode="leak"),onehot_nocens=dict(mode="onehot",cens=False))[name]
log={}; book=[]; tot=dict(passes=0,trials=0,shipped=0,noop=0,gap=0.,rescored=0,wrong_without=0,nonconv=0)
rule0=C.greedy_rule
def position(self,plan,branch,train,terms,move,start,horizon,weights,n_steps):
    r=orig(self,plan,branch,train,terms,move,start,horizon,weights,n_steps)
    if ((base:=self.base[plan.label]).observed[weights>0]==self.arm(plan)).any():
        q,cv,_=fastwarm(self,plan,branch,train,terms,move,start,horizon,weights)
    else: q,cv=np.nan,False
    m=self.mechanisms; noop=False
    if move is not None:
        k=0 if move[0]=="g1" else 1; f=(m._g1 if k==0 else m._g2)[(branch,terms[k])]; fs=[p[1] if k==0 else p[2] for p in f.parts]
        pos=terms[k].index(move[1]); off=[1 if k==0 else len(p[3]) for p in f.parts]
        noop=all(x is None or not x.active[o+pos] for x,o in zip(fs,off)) and not (k==0 and any(x is None for x in fs))
    g=abs(r.risk-q)/abs(r.risk)
    if g>1e-8: print("GAP",f"{g:.1e}","it",r.record.n_iter,"tconv",r.record.converged,cv,"rel",f"{r.record.trace[-1]:.1e}","mechconv",r.candidate.converged,"move",move,"terms",terms,"fail",r.record.failure,"maxinv",f"{r.candidate.inverse.max():.3g}",flush=True)
    book.append((float(q),bool(cv),noop)); return r
def rule(pools,score):
    remaining=[m for p in pools for m in p]; acc=[]; path=[(None,0)]; current=C._finite(score((),None,0)); book.clear(); steps=0; stepped=False
    while remaining:
        ship=[]; red=[]
        for mv in remaining:
            book.clear(); ship.append(C._finite(score(tuple(acc),mv,steps))); red.append(book[-1])
        q=np.array([C._finite(x[0]) if x[1] else -np.inf for x in red]); fin=q[np.isfinite(q)]
        lo=fin.min() if fin.size else np.inf
        cont=(q<=lo+BAND*abs(lo))|~np.isfinite(q)
        gaps=[abs(a-b[0])/abs(a) for a,b,c in zip(ship,red,cont) if c and b[1] and np.isfinite(a)]
        allgaps=[abs(a-b[0])/abs(a) for a,b in zip(ship,red) if b[1] and np.isfinite(a)]
        tot["gap"]=max([tot["gap"],*allgaps]); tot["nonconv"]+=sum(not b[1] for b in red)
        if gaps and max(gaps)>BAND/10: cont[:]=True; tot["rescored"]+=1
        nn=sum(1 for c,b in zip(cont,red) if c and b[2]); tot["noop"]+=nn; tot["shipped"]+=int(cont.sum())-max(0,nn-1)
        vals=[a if c else b[0] for a,b,c in zip(ship,red,cont)]
        best=int(np.argmin(vals)); tot["passes"]+=1; tot["trials"]+=len(ship)
        tot["wrong_without"]+=int(best!=int(np.argmin([b[0] for b in red])))
        if not vals[best]<current and not stepped: steps+=1; stepped=True; continue
        stepped=False; mv=remaining.pop(best); acc.append(mv); path.append((mv,steps)); current=vals[best]
    log.setdefault("paths",[]).append(path); return path
bad=0; t=time.time(); done=0
for seed in range(S):
    if time.time()-t>75: break
    data=make(300,3,3,2,100+seed,**D) if len(sys.argv)>4 else make(300,3,3,2,seed,**D)
    C._HazardSelector.position=orig; C.greedy_rule=rule0; r0=fit(data,2)
    parts.clear(); last.clear(); WG.clear(); C._HazardSelector.position=position; C.greedy_rule=rule; r1=fit(data,2)
    a,b=r0.to_frame().select_dtypes("number"),r1.to_frame().select_dtypes("number")
    same=a.equals(b) and all(r0.selection[k].moves==r1.selection[k].moves and r0.selection[k].n_steps==r1.selection[k].n_steps for k in r0.selection)
    bad+=not same; done+=1
print(stat,name,"seeds",done,"differ",bad,{k:(float(f"{v:.2g}") if isinstance(v,float) else v) for k,v in tot.items()},flush=True)
