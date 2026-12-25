# law F of exact.py with four plans; python four.py BOUND A0 SHIFT N REPS MODEL(dummy|dose|both)
import os,sys,importlib.util
A=sys.argv[1:]; sys.argv=["exact","/tmp/w319/src",*A[:5]]
sp=importlib.util.spec_from_file_location("ex","/home/user/cleverly-beta-plans/rows/X338/evidence/exact.py"); E=importlib.util.module_from_spec(sp); sys.modules["ex"]=E; sp.loader.exec_module(E)
import numpy as np,pandas as pd,warnings
P={"never":(0,0),"first":(1,0),"second":(0,1),"always":(1,1)}; N=list(P)
def m(s,a,b): return np.mean([E.pl(w,a)*E.py(s,w,a,1,b)+(1-E.pl(w,a))*E.py(s,w,a,0,b) for w in (-1,0,1)])
mu={k:.8*m(0,*v)+.2*m(1,*v) for k,v in P.items()}
Xd=lambda l,h,w: np.column_stack([np.ones(len(w))]+[np.full(len(w),float(str(l)==k)) for k in N[1:]])
Xs=lambda l,h,w: np.column_stack([np.ones(len(w)),np.full(len(w),float(sum(P[str(l)])))])
MM={"dummy":(Xd,("1",*N[1:])),"dose":(Xs,("1","dose"))}
TR={k:mu[k]-mu["never"] for k in N[1:]}|{"dose":np.polyfit([0,1,1,2],[mu[k] for k in N],1)[0]}
def one(s):
    warnings.simplefilter("ignore"); d=E.law(E.n,np.random.default_rng([79,s])); r=[]
    for mod in (["dummy","dose"] if A[5]=="both" else [A[5]]):
        X,T=MM[mod]
        f=E.LTMLE(P,reference=None,msm=E.MSM(design=X,terms=T,design_kind="known"),g_bounds=E.bound if E.bound=="auto" else (float(E.bound),1.),n_folds=1,outcome_learner=E.C(),pseudo_learner=E.R(),treatment_learner=E.C(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["S","W"],time_varying=[[],["L2"]])
        sh={c.regimen.label:max(np.mean(E.CP(c.cumulative_unbounded,c.cumulative,nd.time,nd.trained_on)) for nd in c.scored_nodes) for c in f.repeats[0].msm_fits[0].fits}
        # history cells at visit 2 (S,W,L | A1=1,A2=1) with no follower
        k=d[(d.A1==1)&(d.A2==1)]; empty=12-len(k.groupby(["S","W","L2"]))
        for k,e in f.estimates.items():
            t=k[12:-1]
            if t not in TR: continue
            reads=("never",t) if mod=="dummy" else ("never","always")
            r.append(dict(k=t,psi=e.psi,lo=e.plugin_interval[0],hi=e.plugin_interval[1],se=e.plugin_std_error,sh=max(sh[a] for a in reads),empty=empty,st=e.inference,**{"s_"+a:b for a,b in sh.items()}))
    return r
if __name__=="__main__":
    with E.ProcessPoolExecutor(4) as ex: D=pd.DataFrame([a for z in ex.map(one,range(E.reps),chunksize=5) for a in z])
    print(A,"empty follower cells of always per draw",round(D["empty"].mean(),2), "clipped",{k:round(D["s_"+k].mean(),3) for k in N})
    for k,g in D.groupby("k"):
        t=TR[k]; c=lambda q:f"{((q.lo<=t)&(q.hi>=t)).mean():.3f}({len(q)})" if len(q) else "none"
        print(f"{k:7s} cov {c(g)} SE/SD {np.sqrt((g.se**2).mean())/g.psi.std():.3f} bias/SD {(g.psi.mean()-t)/g.psi.std():+.2f} withheld {(g.sh>.05).mean():.3f} kept {c(g[g.sh<=.05])} status {g.st.value_counts().to_dict()}")
