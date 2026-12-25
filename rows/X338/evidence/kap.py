# source 1 of the blip: squared share with and without kappa.  python kap.py BOUND C0 N REPS A2INT
import sys; a2=float(sys.argv.pop())
src=open("/home/user/cleverly-beta-plans/rows/X338/evidence/ret.py").read()
src=src.replace("A2=(g.random(n)<.5).astype(int)","A2=(g.random(n)<expit(a2+1.0*W)).astype(int)")
pre=src.split("def one(s)")[0]; exec(pre)
from cleverly.longitudinal.estimator import _clipped_prefix as CP
def one(s):
    warnings.simplefilter("ignore"); d=law(n,np.random.default_rng([55,s]))
    f=BlipProjection(features={2:["W"]},g_bounds=(float(bound),1.),n_folds=2,outcome_learner=GLM(),pseudo_learner=GLM(),treatment_learner=GLM(),simultaneous=False,random_state=1).fit(d,outcome="Y",treatment=["A1","A2"],censoring=["C1","C2"],baseline=["W"],time_varying=[[],["L2"]])
    rows=(d.C1==1).to_numpy(); raw=f.retention.factors[:,0]; b=f.retention.cumulative[:,0]; ck=(raw[rows]<b[rows]-1e-12); k=1/b[rows]
    phi=np.column_stack([np.ones(rows.sum()),d.W.to_numpy()[rows]]); L=np.linalg.solve(np.asarray(f.prefix_fits[1].means[2:])[[0,1,1,2]].reshape(2,2),phi.T).T
    o=[]
    for j,(nm,e) in enumerate((x for x in f.items() if x[0].startswith("blip_projection[A2"))):
        pl=a=c=0.
        for cell in f.node_fits[1].msm_fits[0].fits:
            for nd in cell.scored_nodes:
                q=np.asarray(nd.trained_on); cl=np.asarray(CP(cell.cumulative_unbounded,cell.cumulative,nd.time,nd.trained_on),float); w=L[q,j]**2; v=w*k[q]**2
                pl=max(pl,cl.mean()); a=max(a,(w*cl).sum()/w.sum()); c=max(c,(v*cl).sum()/v.sum())
        o.append(dict(k=nm,psi=e.psi,se=e.plugin_std_error,lo=e.plugin_interval[0],hi=e.plugin_interval[1],ret=ck.mean(),pl=pl,a=a,c=c))
    return o
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex: D=pd.DataFrame([a for z in ex.map(one,range(reps),chunksize=5) for a in z])
    print(sys.argv[1:],a2)
    for nm,g in D.groupby("k"):
        m=g.psi.mean(); cov=lambda q: f"{((q.lo<=m)&(q.hi>=m)).mean():.3f}({len(q)})" if len(q) else "none"
        p=g[["ret","pl","a"]].max(axis=1)<=.05; z=p&(g.c>.05)
        print(nm,"retention clipped %.3f plain %.3f sq without kappa %.3f sq with kappa %.3f"%(g.ret.mean(),g.pl.mean(),g.a.mean(),g.c.mean()),"SE/SD %.3f"%(np.sqrt((g.se**2).mean())/g.psi.std()),"cov",cov(g),"| kept by plan text",cov(g[p]),"of which withheld with kappa",cov(g[z]))
