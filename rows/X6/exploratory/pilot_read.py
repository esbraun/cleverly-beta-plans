"""X6 (a) exploratory: re-read the committed pilot (no fits). Per cell and early/late target:
mean/rms SE ratio, efficiency ratios, coverage of identity, logit/atanh, and oracle-SD intervals,
one-sided misses, corr(estimate, SE), cv(SE)."""
import numpy as np, pandas as pd
from scipy.stats import norm
from tests.studies import continuous_survival_law as law
p = pd.read_csv('tests/studies/continuous_survival_pilot.csv.gz', low_memory=False)
p = p[p.refusal.isna() | (p.refusal == '')]
z = norm.ppf(0.975)
eff = {}
for code, cause in law.CAUSES.items():
    for t in law.TIMES:
        e = law.efficiency_sd(code, t)
        eff[law.level_name('treated', cause, t)] = e['treated']
        eff[law.level_name('control', cause, t)] = e['control']
        eff[law.difference_name(cause, t)] = e['difference']
rows = []
for label in ['both_cf_1k', 'both_fs_1k', 'both_cf_4k', 'both_fs_4k']:
    g0 = p[p.label == label]
    n = int(g0.n.iloc[0])
    for name, g in g0.groupby('estimand', sort=False):
        est, se, tr = g.estimate.values, g.std_error.values, g.truth.values[0]
        sd = est.std(ddof=1); esd = eff[name] / np.sqrt(n)
        diff = name.startswith('ate')
        if diff:
            f = lambda x: np.arctanh(x); fi = np.tanh; fp = lambda x: 1 / (1 - x**2)
        else:
            f = lambda x: np.log(x / (1 - x)); fi = lambda y: 1 / (1 + np.exp(-y)); fp = lambda x: 1 / (x * (1 - x))
        lo, hi = est - z * se, est + z * se
        llo, lhi = fi(f(est) - z * se * fp(est)), fi(f(est) + z * se * fp(est))
        rows.append(dict(cell=label, estimand=name.replace('cif_regimen', 'cif').replace('ate_regimen[treated vs control, ', 'rd['),
            truth=round(tr, 4), sd_eff=sd / esd, meanse_sd=se.mean() / sd, rmsse_sd=np.sqrt((se**2).mean()) / sd,
            rmsse_eff=np.sqrt((se**2).mean()) / esd, cv_se=se.std() / se.mean(), corr=np.corrcoef(est, se)[0, 1],
            cov_id=np.mean((lo <= tr) & (tr <= hi)), miss_lo=np.mean(hi < tr), miss_hi=np.mean(lo > tr),
            cov_logit=np.mean((llo <= tr) & (tr <= lhi)), cov_eff=np.mean(np.abs(est - tr) <= z * esd),
            cov_sd=np.mean(np.abs(est - tr) <= z * sd)))
out = pd.DataFrame(rows)
pd.set_option('display.width', 250); pd.set_option('display.max_rows', 200)
print(out.round(3).to_string(index=False))
