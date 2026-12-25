import pandas as pd,numpy as np,sys
sys.path.insert(0,"."); import sim
from scipy.special import expit,logit
def load(fs):
    d=pd.concat([pd.read_csv(f"./{f}") for f in fs]); T={c:sim.truth(*[sim.parse(c)[i] for i in (1,2,7)]) for c in d.cfg.unique()}
    t=np.array([T[c] for c in d.cfg]); d["t"]=t[:,0]; d["t1"]=t[:,0]-t[:,1]; d["t2"]=t[:,0]-t[:,2]; return d
RULES={"every fit":lambda d,s:np.ones(len(d),bool),"plan":lambda d,s:(d.U<=.35)&(d.hat<=.8*s),"U<=.25":lambda d,s:(d.U<=.25)&(d.hat<=.8*s),"U<=.15":lambda d,s:(d.U<=.15)&(d.hat<=.8*s),"U<=.05":lambda d,s:(d.U<=.05)&(d.hat<=.8*s),
 "z>=3 vs both":lambda d,s:(np.fmin(d.d1/d.sd1.clip(1e-9),1e9)>=3)}
if __name__=="__main__":
    d=load(sys.argv[1:])
    for nm,ru in RULES.items():
        if nm.startswith("z"): continue
        print("==",nm)
        for c,g in d.groupby("cfg",sort=False):
            o=f"{c:40}"
            for e,s in (("ext",g.se),("ext1",g.sd1),("ext2",g.sd2)):
                ok=g[e].notna(); L=ru(g,s)&ok; o+=f" | {L.mean():.3f} {g[e][L].mean():.3f} {(L&(g[e]==0)).mean():.4f}"
            print(o)
