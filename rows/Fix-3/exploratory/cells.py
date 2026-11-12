import pandas as pd, numpy as np
from scipy import stats
cells = {
 'tmle3_stratified': ['v2_ey1__correctly_specified','v2_ate__correctly_specified','v2_ey0__correctly_specified','v2_att__correctly_specified','v0_ey1__correctly_specified','v2_ate_crossfit__correctly_specified','v2_ey1_crossfit__correctly_specified'],
 'drtmle_stratified': ['v2_ate__correctly_specified','v0_ate__correctly_specified','marginal_ate__correctly_specified'],
 'tmle3_stratified_msm': ['identity_v2_a__correctly_specified','identity_v0_a__correctly_specified','identity_v2_intercept__correctly_specified','identity_v2_w__correctly_specified'],
 'npcausal_stratified_incremental': None,
 'drtmle_composite': None,
 'drtmle_mar_multi_arm': None,
}
for d, cs in cells.items():
    r = pd.read_parquet(f'tests/canonical/{d}/property-replicates.parquet')
    if cs is None:
        cs = [c for c in r.cell.unique() if c.endswith('correctly_specified') or 'calib' in c]
    for c in cs:
        s = r[(r.cell==c)]
        if s.empty: continue
        s = s[np.isfinite(s.estimate)&np.isfinite(s.std_error)]
        e, se, t = s.estimate.values, s.std_error.values, s.truth.values
        T = (e-t)/se
        q = np.quantile(np.abs(T), 0.95)
        df_needed = None
        for df in range(2, 2000):
            if stats.t.ppf(0.975, df) <= q:
                df_needed = df; break
        cov = np.mean(np.abs(T)<=1.959964)
        print(f"{d:32s} {c:45s} R={len(s):5d} p={s.property.iloc[0][:20]:20s} se_ratio={se.mean()/e.std(ddof=1):.3f} cov={cov:.4f} q95|T|={q:.3f} df_needed={df_needed} skewT={stats.skew(T):.2f} kurtT={stats.kurtosis(T):.2f} meanT={T.mean():.3f} sdT={T.std():.3f}")
