"""The plan's rule and the smallest fix, on the default fit and the registered spline fit. No learner is fitted.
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
# smallest fix tried: the width test reads only fits whose reductions train on the rows they predict
import rule; from cleverly.data import CausalData
from sklearn.linear_model import Ridge, LassoCV
rule.declare()
inner=rule.flexible
def fixed(s,d): return () if s._foldwise(d) else inner(s,d)
f,_=M.draw("two","binary",1000,np.random.default_rng([991361,0,1000]))
D={kn:CausalData.from_frame(f,outcome="Y",treatment="A",covariates=["V","W"],treatment_probabilities={0:"p0",1:"p1"} if kn else None) for kn in(0,1)}
from tests.studies import drtmle_foldwise as FW
spl=FW._reduced_learners(FW.Fit(reduced="spline_qr"))
C=dict(default={},spline_qr_registered=dict(zip(K,spl)),r100=red("r100"),in_sample_r100=dict(cross_fit=False,**red("r100")),in_sample_ridge=dict(cross_fit=False,**{**red("lin"),K[2]:Ridge()}),in_sample_lassocv=dict(cross_fit=False,**{**red("lin"),K[2]:LassoCV()}))
for nm,kw in C.items():
    e=DRTMLE(**({"outcome_learner":log(),"treatment_learner":log()}|kw if nm!="default" else {}))
    for kn in (0,1): print(f"{nm:24s} declared={kn} plan={inner(e,D[kn])} fixed={fixed(e,D[kn])}")
