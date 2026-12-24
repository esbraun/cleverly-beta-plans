"""Replay the fold rules of labelled S5 z=1 draws as known rules: on fresh samples and on their own."""
import os,sys,warnings
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS"): os.environ[k]="1"
warnings.filterwarnings("ignore"); sys.path[:0]=[os.getcwd(),"/tmp"]
import numpy as np, pandas as pd
from multiprocessing import Pool
from tests.studies import _learned_rule_ovb_limits_law as law, learned_rule_ovb_limits as lr, learned_rule_ovb_limits_properties as lrp
from tests.studies import _learned_rule_intermediate_law as im
from cleverly.estimators import TMLE
from cleverly.interventions import Rule, Static
from cleverly.inference.influence import arm_variance_share as S
from cleverly.interventions.learned import fold_rules
K=[k for k in lrp._payloads(lr.STUDY,None) if k[0][1]=="S5"]
grid=law.level_grid(1.0); G=im.GRID
R=int(sys.argv[1])
def rulefit(frame,codes,seed):
    tab={w2:codes[grid.covariates[:,1]==w2] for w2 in im.W2_LEVELS}
    def d(w):
        w1=np.asarray(w["W1"],float); w2=np.asarray(w["W2"],float); ix=np.clip(np.rint((w1-G[0])/(G[1]-G[0])).astype(int),0,G.size-1)
        return np.where(w2==1,tab[1.0][ix],tab[0.0][ix]).astype(int)
    e=im.estimator(im.declared_learner(),seed,known=True)
    e.interventions=[Rule(d,name="r",rule_kind="known"),Static(0,name="s0")]
    r=e.fit(frame,outcome="Y",treatment="A",covariates=list(im.COVARIATES),intermediate="Z")[1.0]
    a=np.asarray(r.data.treatment).astype(int); f=np.asarray(d({"W1":frame["W1"],"W2":frame["W2"]}))
    n1=int(((a==1)&(f==1)&(np.asarray(r.data.intermediate)==1)).sum())
    t=grid.value(grid.onehot(codes)); t0=grid.value(grid.onehot(np.zeros(codes.size,int)))
    x,y=r["ey_regime[r]"],r["ey_regime[s0]"]
    return dict(n1=n1,z=(x.psi-t)/x.std_error,err=x.psi-t,se=x.std_error,z0=(y.psi-t0)/y.std_error,label=x.support.label)
def one(i):
    key=K[i]; f=lrp._draw(key); fit=law.fit("S5",f,key[0][6]); codes=law.split_rules("S5",fit,1.0)[0].codes
    out=[dict(i=i,kind="own",**rulefit(f,codes[:,0],key[0][6]))]
    for r in range(R):
        s=10_000_000+i*1000+r; out.append(dict(i=i,kind="fresh",**rulefit(law.draw("S5",im_n,s),codes[:,r%codes.shape[1]],s)))
    return out
im_n=2000
if __name__=="__main__":
    z=pd.read_pickle("/tmp/z1.pkl"); ids=z.index[z.support=="experimental"].tolist()
    ids=ids[:int(sys.argv[2])] if len(sys.argv)>2 else ids
    with Pool(4) as p: d=pd.DataFrame([r for o in p.imap_unordered(one,ids) for r in o])
    d.to_pickle("/tmp/replay.pkl")
    for k,g in d.groupby("kind"):
        for nm,h in (("all",g),("n1 1-20",g[(g.n1>0)&(g.n1<=20)])):
            if len(h): print(k,nm,len(h),"n1 med",h.n1.median(),"cov",(h.z.abs()<1.96).mean(),"meanz",h.z.mean(),"sdz",h.z.std(),"static0 cov",(h.z0.abs()<1.96).mean(),"mean z0",h.z0.mean(),h.label.value_counts().to_dict())
