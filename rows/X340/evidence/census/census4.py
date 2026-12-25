"""census4.py SLUG REPS OUT BUDGET : census3 on the library that has the rule (PYTHONPATH picks it).
Records per estimate: R (bound_ratio), z (a scored clipped row with a nonzero term reads a raw 0), the old 5% flag, T2, and the new status."""
import os; os.environ.setdefault("SH","0/1")
S=open("/tmp/census/raw0.py").read()
head=S.split("# ---- hazard routes")[0]
exec(head)
def share(fit):
    s=0.;z=False
    for nd in fit.scored_nodes:
        r=E._clipped_prefix(fit.cumulative_unbounded,fit.cumulative,nd.time,nd.trained_on)
        if r.size: s=max(s,float(np.mean(r)))
    if s==0: return 0.,False
    if fit.hazard_clever is not None: z=bool(((fit.hazard_clever!=0)&(fit.cumulative_unbounded[:,:fit.horizon]<=0)).any())
    else: z=any(bool((np.asarray(q.trained_on)&(fit.cumulative_unbounded[:,q.time-1]<=0)&(np.asarray(q.clever*(q.pseudo_outcome-q.targeted))!=0)).any()) for q in fit.steps)
    return s,z
EXTRA=[]
orig=E._estimates
def patched(data,fits,scaler,reference,**kw):
    r=orig(data,fits,scaler,reference,**kw); INFO["calls"]+=1; mode=kw.get("truncation","off")
    if mode=="off": INFO["off"]+=1; return r
    sh={id(f):share(f) for f in fits.values()}; ad={id(f):mode=="auto" and E._admits_small(f) for f in fits.values()}; lev={}
    for name,e in r.estimates.items():
        fs=r.contributors[name]; s=max(sh[id(f)][0] for f in fs); z=any(sh[id(f)][1] for f in fs)
        t2=any(ad[id(f)] for f in fs) and bool(E.influence_row(name,np.asarray(e.influence_curve,float),cluster=data.cluster).variance_rel_sd>E.SPARSE_INFLUENCE_THRESHOLD)
        o=s>.05 or t2 or any(lev.get(id(f),False) for f in fs if len(fs)==2)
        if len(fs)==1: lev[id(fs[0])]=o
        REC.append((KEY[0],KEY[1],KEY[2],name,mode,s,e.bound_ratio,z,o,t2,str(e.inference),"H" if fs[0].hazard_clever is not None else "I",data.n,e.psi,*e.plugin_interval,e.plugin_std_error))
    return r
E._estimates=patched
tail="def fit_replicates("+S.split("def fit_replicates(")[1]
tail=tail.replace('"label cell rep name mode share R t2 status new eng n".split()','"label cell rep name mode share R z old t2 status eng n psi lo hi se".split()')
i=tail.index("    pd.DataFrame(EXTRA"); j=tail.index("INFO[\"sec\"]"); tail=tail[:i]+"    "+tail[j:]
tail=tail.replace("rebind()\n","")
exec(tail)
