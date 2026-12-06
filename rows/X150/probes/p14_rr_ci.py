"""RR/OR interval scale: log-scale half-width vs the delta-method SE, single draw and repeats."""
import warnings, numpy as np
warnings.filterwarnings("ignore")
from scipy.stats import norm
from sklearn.linear_model import LogisticRegression
from cleverly import CausalStudy, PointTreatment, RiskRatio, OddsRatio
from _law import *
LR=lambda: LogisticRegression(max_iter=2000)
df=draw(1500,31)
st=CausalStudy(df,design=PointTreatment(outcome="Y",treatment="A",adjustment=COV))
z=norm.ppf(0.975)
for est,nm in [(RiskRatio(reference=0),"rr"),(OddsRatio(reference=0),"or")]:
  for R in [1,3]:
    r=st.identify(est).estimate(outcome_learner=LR(),treatment_learner=LR(),random_state=5,repeats=R)
    e=r[nm]; l,u=e.ci
    ic=e.influence_curve
    se_ic=None if ic is None else np.sqrt(np.sum(ic**2))/len(ic)
    print(f"{nm} R={R}: psi={e.psi:.5f} ci=({l:.5f},{u:.5f}) std_error={e.std_error:.6f} se_log_from_ci={(np.log(u)-np.log(l))/(2*z):.6f} std_error/psi={e.std_error/e.psi:.6f} ic-se={se_ic} scale={e.scale} pv={e.pvalue:.3g}")
    print("    to_frame:", r.to_frame()[["psi","std_err","ci_lower","ci_upper"]].values.round(6).tolist())
