"""Reasons of today's label for several visits. python today2.py <in 1|5 folds>"""
import warnings,re,sys,numpy as np
sys.path.insert(0,"/home/user/x413")
import visits3 as W
from visits3 import LAWS,LTMLE,LR,GLM
from collections import Counter
warnings.filterwarnings("ignore")
def one(z):
    k,i,F=z; L=LAWS[k](); d,G=L["draw"](np.random.default_rng([1,i])); K=L["K"]; base=["X"]+(["S"] if L["grp"] else [])
    if not L["grp"]: d=d.drop(columns="S")
    f=LTMLE({"always":1,"never":0},reference="never",n_folds=F,outcome_learner=LR(),pseudo_learner=GLM(),treatment_learner=LR(),simultaneous=False,random_state=1).fit(d,outcome="Y",baseline=base,treatment=[f"A{t}" for t in range(1,K+1)],time_varying=[[]]+[[f"L{t}"] for t in range(2,K+1)])
    return [(k,F,("always" if "always" in n and n.startswith("ey") else "never" if n.startswith("ey") else "ate"),e.support.label,re.sub(r"[\d.]+","#",e.support.reason or "")[:170]) for n,e in f.estimates.items()]
if __name__=="__main__":
    from multiprocessing import Pool
    ks=[k for k in LAWS if k.split()[0] in "V5,Z1,N3,Z6,V9,Y7".split(",")]
    with Pool(4) as p: c=Counter(r for x in p.map(one,[(k,i,F) for k in ks for F in (1,5) for i in range(6)]) for r in x)
    for k,v in sorted(c.items()): print(v,k)
