"""Check the quickstart's decision rule against its own E-value curve."""
import numpy as np
from cleverly import ATE, CausalStudy, PointTreatment
from cleverly.datasets import make_linear_ate
from sklearn.linear_model import LinearRegression, LogisticRegression
df, _ = make_linear_ate(n=2000, seed=7)
effect = CausalStudy(df, design=PointTreatment(outcome="Y", treatment="A",
                adjustment=("W1","W2","W3","W4"))).identify(ATE(reference=0))
fit = effect.estimate(outcome_learner=LinearRegression(),
               treatment_learner=LogisticRegression(C=np.inf, max_iter=1000),
               cross_fit=False, random_state=7)
print("Published 95% CI [1.422, 1.603]. Observed", fit["ate"].ci)
v = fit.sensitivity.evalue()
print("Quickstart implies both links must reach",v.point,"to explain away the estimate")
print("Converted risk ratio", v.risk_ratio, "approximate",v.approximate)
for line in v.plot(max_strength=8).axes[0].lines:
    x,y = line.get_data()
    i = np.argmin(np.abs(np.asarray(x)-3))
    print(line.get_gid(),line.get_label(), "at",x[i],y[i])
short = " ".join(str(fit.assess().summary()).split())
print("Trade-off mentioned:", "trade off" in short)
print(short[short.index("E-value"):][:345])
print("Comparator: standalone report")
print(v.summary())
