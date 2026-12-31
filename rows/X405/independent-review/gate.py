"""Shipped gate functions and failure accounting under the plan's reading of a withheld draw, and with the smallest fix.
Seeded rows: calibrated errors, W draws withheld -> covered 0. Control: a curve-alone SE that is NOT too small (term unnecessary)."""
import numpy as np, pandas as pd
from scipy.stats import norm
from tests.studies import learned_rule_fold_covariance_properties as f, learned_rule_optimal_regret_properties as r
from tests.studies.evidence.inference import clopper_pearson as cp
rng=np.random.default_rng(405)
def gate(m,fam,cell,N,scale,w):
    e=rng.standard_normal(N); held=rng.random(N)<w
    cov=np.abs(e)<=norm.ppf(.975)*scale
    def row(k,n):
        i=cp(int(k),int(n),confidence_level=.99); return pd.Series(dict(coverage_ci_lower=i.low,coverage_ci_upper=i.high,se_ratio_ci_lower=1.,se_ratio_ci_upper=1.))
    d=row((cov&~held).sum(),N); s=row((cov&~held).sum(),(~held).sum())
    p=(lambda x:m.row_passes(fam,cell,x)) if m is f else (lambda x:m.row_passes(fam,x))
    fix=d.copy(); fix["coverage_ci_upper"]=s["coverage_ci_upper"]
    return p(d),p(fix),p(s),round((cov&~held).sum()/N,4),round((cov&~held).sum()/(~held).sum(),4)
S=f.study; Q=r.study
cases=[("F necessity curve_alone",f,S.NECESSITY,"no_effect__value__curve_alone",30000,.908,.008),
("F necessity curve_alone",f,S.NECESSITY,"no_effect__value__curve_alone",30000,.908,0.),
("R necessity no_allowance",r,Q.NECESSITY,"covariates_20__value__no_allowance",8000,.915,.02),
("R necessity no_allowance",r,Q.NECESSITY,"covariates_20__value__no_allowance",8000,.915,0.),
("F settled ceiling",f,S.SETTLED,"settled__none",8000,1.24,.01),
("F settled ceiling",f,S.SETTLED,"settled__none",8000,1.24,0.),
("R regret ceiling",r,Q.COVERAGE,"covariates_10_500_rows__value",8000,1.24,.01),
("R regret ceiling",r,Q.COVERAGE,"covariates_10_500_rows__value",8000,1.24,0.)]
for n,m,fam,cell,N,sc,w in cases:
    o=[gate(m,fam,cell,N,sc,w) for _ in range(200)]
    print("%-26s N=%d W/N=%.3f  shown cov %.3f  passes: plan %.2f | upper end from shown %.2f"%(n,N,w,np.mean([x[4] for x in o]),np.mean([x[0] for x in o]),np.mean([x[1] for x in o])))
# committed control coverage, to price the margin today
for m in (f,r):
    t=pd.read_csv(m.STUDY.artifact("properties.csv")); t=t[t.property==m.study.NECESSITY]; print(t[["cell","coverage","coverage_ci_upper"]].to_string(index=False))
