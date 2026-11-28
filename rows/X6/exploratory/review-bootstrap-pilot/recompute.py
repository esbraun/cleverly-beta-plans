import numpy as np, pandas as pd
from tests.studies import continuous_survival_bootstrap_pilot as pilot, continuous_survival_bootstrap as study
from tests.studies import repeated_sizing as sizing
rows = pilot.read()
k = pilot.kept_rows(rows, "in_sample")
k = k[k.estimand.isin(study.ROWS)]
print("draws", pilot.draws(rows,"in_sample"), "failed", pilot.failed_draws(rows,"in_sample"), "fits", k.replicate.nunique())
ck = pilot.calibration_checks(rows, 3200)
v4 = pd.read_csv("tests/canonical/continuous_survival_variance/summary.csv")
v4 = v4[v4.scenario=="v4_in_sample"].set_index("estimand")
out=[]
for name,g in k.groupby("estimand"):
    b=g.bootstrap_std_error.values; w=g.wald_std_error.values; n=len(g)
    r=b.mean()/w.mean()
    # delta-method SE of ratio of means (paired)
    d = (b - r*w)/w.mean()
    se_r = d.std(ddof=1)/np.sqrt(n)
    pc=g.percentile_covered.values; wc=g.wald_covered.values
    diff=pc.mean()-wc.mean(); disc=np.mean(pc!=wc)
    se_diff=np.std(pc-wc,ddof=1)/np.sqrt(n)
    sd=g.estimate.std(ddof=1)
    wr=w.mean()/sd
    v=v4.loc[name]
    # z of pilot wald ratio vs v4: SD of ratio approx ratio/sqrt(2(n-1)) (normal) -> use bootstrap
    rng=np.random.default_rng(0); est=g.estimate.values
    bs=[w[i].mean()/est[i].std(ddof=1) for i in (rng.integers(0,n,n) for _ in range(2000))]
    z=(wr-v.se_ratio)/np.std(bs)
    anch=r*v.se_ratio
    p_anch=float(sizing.calibration_pass(study.MARGINS,3200,np.array([anch]),v.coverage)[0])
    p_anch_rowcov=float(sizing.calibration_pass(study.MARGINS,3200,np.array([anch]),v.coverage+diff)[0])
    out.append(dict(row=name[:40],n=n,pct_cov=pc.mean(),boot_ratio=b.mean()/sd,wald_ratio=wr,paired=r,se_paired=se_r,
        cov_diff=diff,disc=disc,se_diff=se_diff,v4_ratio=v.se_ratio,v4_cov=v.coverage,z=z,anch=anch,p_anch=p_anch,p_anch_rowcov=p_anch_rowcov,
        se_paired_3200=se_r*np.sqrt(n/3200), se_diff_3200=se_diff*np.sqrt(n/3200)))
t=pd.DataFrame(out)
pd.set_option("display.width",250); pd.set_option("display.max_columns",30)
print(t.round(4).to_string())
print(ck[["estimand","plug_in_pass"]].round(3).to_string())
print("family anchored", np.prod(t.p_anch), "expected red", (1-t.p_anch).sum())
print("family anchored rowcov", np.prod(t.p_anch_rowcov), (1-t.p_anch_rowcov).sum())
for R in (3200,4000,4800,5600,6400,7200,7600):
    p=[float(sizing.calibration_pass(study.MARGINS,R,np.array([a]),c)[0]) for a,c in zip(t.anch,t.v4_cov)]
    p1=[float(sizing.calibration_pass(study.MARGINS,R,np.array([1.0]),c)[0]) for c in t.v4_cov]
    pc_=[float(sizing.calibration_pass(study.MARGINS,R,np.array([a]),0.95)[0]) for a in t.anch]
    print(R, "anch", round(np.prod(p),3), "exp red", round(sum(1-np.array(p)),2), "| ratio1 v4cov", round(np.prod(p1),3), "| anch cov.95", round(np.prod(pc_),3))
print("at_target", pilot.at_target_count())
print(pilot.budget_cpu_hours(rows), pilot.seconds(rows))
zz=((t.cov_diff-t.cov_diff.mean())/t.se_diff); print("chi2", (zz**2).sum())
from scipy.stats import chi2; print("p", chi2.sf((zz**2).sum(), 11))
for R in (3200,5600,6400,7600):
    p=[float(sizing.calibration_pass(study.MARGINS,R,np.array([a]),c+d)[0]) for a,c,d in zip(t.anch,t.v4_cov,t.cov_diff)]
    print(R,"rowdiff family",round(np.prod(p),3),"exp red",round(sum(1-np.array(p)),2))
# paired ratio excludes 1 at 3200?
print("exclude1 at 3200:", int(((t.paired-1).abs() > 2.576*t.se_paired_3200).sum()))
print("exclude1 at 6400:", int(((t.paired-1).abs() > 2.576*t.se_paired_3200/np.sqrt(2)).sum()))
