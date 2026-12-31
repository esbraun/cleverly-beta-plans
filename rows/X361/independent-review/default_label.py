"""The support classification of DRTMLE() against a tree fit that reads supported.
Run from any folder. Set TMLE to a cleverly-tmle checkout at f692d5fe."""
import os,sys,time,warnings
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS"): os.environ.setdefault(v,"1")
H=os.path.dirname(os.path.abspath(__file__)); T=os.environ.get("TMLE","/home/user/cleverly-tmle")
sys.path[:0]=[H,H+"/../probes",H+"/../evidence",T]
warnings.simplefilter("ignore")
import screen as S, numpy as np
M=S.M
from cleverly.estimators import DRTMLE
from crossfit import red,log,K
from cleverly import _support as SS
from cleverly.data import CausalData
f,_=M.draw("two","binary",1000,np.random.default_rng([991361,0,1000]))
d=CausalData.from_frame(f,outcome="Y",treatment="A",covariates=["V","W"])
a=DRTMLE(outcome_learner=log(),treatment_learner=log(),**red("t40")); b=DRTMLE()
import dataclasses
ca,cb=[SS.classify(e,d,("ate",)) for e in (a,b)]
diff=[x.name for x in dataclasses.fields(ca) if getattr(ca,x.name)!=getattr(cb,x.name)]
print("fields that differ, trees-explicit (reads supported) vs DRTMLE():",diff)
for x in diff: print(x,getattr(ca,x),getattr(cb,x))
import rule
rule.declare()
for nm,e in dict(default=b,trees=a,glm=DRTMLE(outcome_learner=log(),treatment_learner=log(),**red("lin"))).items(): print(nm,"plan calls flexible:",rule.flexible(e,d))
