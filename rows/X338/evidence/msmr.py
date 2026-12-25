"""R of a working-model coefficient on law F (exact.py): shares withheld, and the unclipped fit on the same draws.
python msmr.py OUT MODEL ENGINE FOLDS BOUND A0 SHIFT N REPS SEED [jobs]   MODEL: strat (two plans), dummy (four, no intercept), dose (four)"""
import sys; A=sys.argv[:]; out,model,eng,folds,bound,a0_,sh_,n_,reps_,seed=A[1:11]; J=int(A[11]) if len(A)>11 else 4
EV="/home/user/cleverly-beta-plans/rows/X338/evidence/"; SRC="/home/user/cleverly-tmle/src"
sys.argv=["x",SRC,bound,a0_,sh_,n_,reps_]; exec(open(EV+"exact.py").read().split("def one(s)")[0]); seed=int(seed); folds=int(folds)
from cleverly.longitudinal import SDR
P4={"never":(0,0),"first":(1,0),"second":(0,1),"always":(1,1)}; N4=list(P4)
def m4(s,a,b): return np.mean([pl(w,a)*py(s,w,a,1,b)+(1-pl(w,a))*py(s,w,a,0,b) for w in (-1,0,1)])
mu={k:.8*m4(0,*v)+.2*m4(1,*v) for k,v in P4.items()}
if model=="strat": PL,XX,TT=P,X,T; TR={f"always:S{s}":mean(s,1)-mean(s,0) for s in (0,1)}|{f"S{s}":mean(s,0) for s in (0,1)}
elif model=="dummy": PL,TT=P4,tuple(N4); XX=lambda l,h,w: np.column_stack([np.full(len(w),float(str(l)==k)) for k in N4]); TR=mu
else: PL,TT=P4,("1","dose"); XX=lambda l,h,w: np.column_stack([np.ones(len(w)),np.full(len(w),float(sum(P4[str(l)])))]); b_=np.polyfit([0,1,1,2],[mu[k] for k in N4],1); TR={"1":b_[1],"dose":b_[0]}
def om(cell):
    add=np.zeros(len(cell.obs_weights)); sh=0.
    for st in cell.steps:
        i=st.time-1; u,b=cell.cumulative_unbounded[:,i],cell.cumulative[:,i]; t=st.trained_on; c=t&(u!=b); sh=max(sh,c.sum()/max(t.sum(),1))
        add[c]+=(st.clever*(b/np.where(u>0,u,1)-1)*(st.pseudo_outcome-st.targeted))[c]
    return add,sh
def fit(d,b):
    return (SDR if eng=="sdr" else LTMLE)(PL,reference=None,msm=MSM(design=XX,terms=TT,design_kind="known"),g_bounds=b if b=="auto" else (float(b),1.),n_folds=folds,outcome_learner=C(),pseudo_learner=R(),treatment_learner=C(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],baseline=["S","W"],time_varying=[[],["L2"]])
def one(s):
    warnings.simplefilter("ignore"); d=law(n,np.random.default_rng([seed,s])); f,z=fit(d,bound),fit(d,"1e-6"); m=f.repeats[0].msm_fits[0]
    L=np.einsum("jk,ick->icj",np.linalg.inv(m.projection.jacobian),np.asarray(m.model.weighted_design)); a=[om(c) for c in m.fits]; o=[]
    for j,(k,e) in enumerate(f.estimates.items()):
        O=sum(L[:,c,j]*a[c][0] for c in range(len(a))); D=m.influence_curves[:,j]; y=z.estimates[k]
        o.append(dict(s=s,k=k[12:-1],psi=e.psi,se=e.plugin_std_error,lo=e.plugin_interval[0],hi=e.plugin_interval[1],s2=(D+O).var(ddof=1)/D.var(ddof=1),Bs=O.mean()/D.std(ddof=1)*len(D)**.5,R=D.std(ddof=1)/np.sqrt((D+O).var(ddof=1)+len(D)*O.mean()**2),share=max(a[c][1] for c in range(len(a)) if np.abs(L[:,c,j]).max()>1e-9*np.abs(L[:,:,j]).max()),lo0=y.plugin_interval[0],hi0=y.plugin_interval[1],psi0=y.psi))
    return o
if __name__=="__main__":
    with ProcessPoolExecutor(J) as ex: D=pd.DataFrame([a for q in ex.map(one,range(reps),chunksize=5) for a in q])
    D.to_parquet(out); print(A[2:11])
    for k,g in D.groupby("k",sort=False):
        t=TR[k]; cov=lambda lo,hi,q: f"{((q[lo]<=t)&(q[hi]>=t)).mean():.3f}" if len(q) else "none"; w=g.R<.95
        print(f"  {k:10s} cov {cov('lo','hi',g)} unclipped {cov('lo0','hi0',g)} SE/SD {np.sqrt((g.se**2).mean())/g.psi.std():.2f} bias/SD {(g.psi.mean()-t)/g.psi.std():+.2f}; largest plan share {g.share.mean():.3f}; R median {g.R.median():.3f} range {g.R.min():.3f} to {g.R.max():.3f}; withheld {w.mean():.3f}; shown cov {cov('lo','hi',g[~w])} vs {cov('lo0','hi0',g[~w])}")
