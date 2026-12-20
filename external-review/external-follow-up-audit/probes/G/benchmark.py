"""Reproduce the user guide's W1 comparison."""
from sklearn.linear_model import LinearRegression, LogisticRegression
from cleverly import CausalStudy, PointTreatment, ATE
from cleverly.datasets import make_linear_ate
frame,_=make_linear_ate(1000,seed=1)
fit=CausalStudy(frame,design=PointTreatment(outcome='Y',treatment='A',adjustment=('W1','W2','W3','W4'))).estimate(
    ATE(),outcome_learner=LinearRegression(),treatment_learner=LogisticRegression(max_iter=1000),
    cross_fit=False,random_state=1)
b=fit.sensitivity.benchmark(covariates=('W1',),random_state=1)
print("full and reduced residual variance",b.sigma2_long,b.sigma2_short)
print("benchmark cf_y",b.cf_y,"guide claims share explained, expected",1-b.sigma2_long/b.sigma2_short)
print("excess divided by full",b.sigma2_short/b.sigma2_long-1,"unclipped gain_y",b.gain_y)
print(b.summary())
print(fit.sensitivity.omitted_confounding(benchmark=b).summary())
