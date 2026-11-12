"""Planning read for the held-out strata cell: t-band coverage at n = 1,000 and 1,500,
with the constant-arm-cell loss, and the unpooled pass probability. PLANNING ONLY.

Fresh draws on a planning stream (seeds 7_310_000 + 100_000 * k + r), disjoint from every
committed study stream and from the band-t-reference stream (stream_seed). The rule (per
coordinate nu_j = max(Kish_j, 5), the shipped Mammen logit band's c) and the floor were fixed
before this read; it can only choose the held-out cell's n.

Usage (from the cleverly-tmle checkout, its virtualenv):
    python heldout.py N R OUT        # fits, writes OUT.parquet
    python heldout.py --read OUT...  # coverage and pass probabilities
"""
import sys, math, warnings, time
import numpy as np, pandas as pd
from scipy import stats
warnings.filterwarnings('ignore')


def fit_many(n, R, out):
    from tests.studies import stratified_tmle_properties as stp, stratified_law as law
    from tests.studies.canonical_stratified_tmle import fit_cleverly as sfit
    rows, t0 = [], time.time()
    base = 7_310_000 + 100_000 * (n // 500)
    for r in range(R):
        fr = law.sample(n, base + r)
        # constant arm cell: an arm within a stratum whose observed outcomes take one value
        g = fr.groupby(['V', 'A']).Y.nunique()
        constant = bool((g <= 1).any()) or len(g) < 6
        try:
            res = sfit(fr, estimands=stp.CALIBRATION_ESTIMANDS, simultaneous=True)
        except Exception as exc:
            rows.append(dict(r=r, error=repr(exc), constant=constant)); continue
        b = res.simultaneous
        names = list(res.estimates)
        rec = dict(r=r, error=None, constant=constant, refused=b is None,
                   c=float('nan') if b is None else float(b.critical_value))
        zs, ks, ms = [], [], []
        for nm in names:
            e = res[nm]; th = float(law.TRUTH[nm]); psi = float(e.psi); s = float(e.plugin_std_error)
            if e.scale == 'ratio':
                z = abs(float(e.inference_value) - math.log(th)) / s
            elif e.bounds is not None and e.transform is None:
                lo, hi = map(float, e.bounds)
                if not lo < psi < hi or s == 0:
                    z = float('inf') if s > 0 else 0.0
                else:
                    f = lambda x: math.log((x - lo) / (hi - x))
                    z = abs(f(psi) - f(th)) / (s * (hi - lo) / ((psi - lo) * (hi - psi)))
            else:
                z = abs(psi - th) / s if s > 0 else 0.0
            d = e.influence_curve; carrying = int((d != 0).sum()); d = d[d != 0]
            d = d - d.mean() if len(d) else d
            K = float((d**2).sum()**2 / (d**4).sum()) if len(d) and (d**4).sum() > 0 else float('inf')
            zs.append(z); ks.append(K); ms.append(carrying)
        rec['z'] = zs; rec['kish'] = ks; rec['m'] = ms
        rows.append(rec)
        if r % 200 == 0:
            print(n, r, f'{time.time() - t0:.0f}s', flush=True)
    pd.DataFrame(rows).to_parquet(out + '.parquet')
    print('done', n, R, f'{time.time() - t0:.0f}s')


def cp_pass(k, R, lo=0.92, hi=0.98):
    k = np.asarray(k)
    a = np.where(k > 0, stats.beta.ppf(0.005, np.maximum(k, 1), R - k + 1), 0.0)
    b = np.where(k < R, stats.beta.ppf(0.995, k + 1, np.maximum(R - k, 1)), 1.0)
    return (a >= lo) & (b <= hi)


def pass_probability(k_plan, R_plan, R, draws=40_000, seed=20261112):
    """Unpooled predictive: p ~ Beta(k + 1/2, R_plan - k + 1/2), then k_new ~ Bin(R, p)."""
    rng = np.random.default_rng(seed)
    p = rng.beta(k_plan + 0.5, R_plan - k_plan + 0.5, draws)
    k_new = rng.binomial(R, p)
    return float(np.mean(cp_pass(k_new, R)))


def read(outs):
    for out in outs:
        d = pd.read_parquet(out + '.parquet')
        ok = d[d.error.isna()]
        R = len(d)
        cov_t, cov_n, cov_f2, cov_f10, f3w = [], [], [], [], []
        for _, row in ok.iterrows():
            z, K, m = np.asarray(row.z), np.asarray(row.kish), np.asarray(row.m)
            c = row.c
            if row.refused or not np.isfinite(c):
                cov_t.append(False); cov_n.append(False); cov_f2.append(False); cov_f10.append(False)
            else:
                tail = stats.norm.sf(c)
                def cov(floor):
                    nu = np.maximum(K, floor)
                    cj = np.where(np.isinf(nu), c, stats.t.isf(tail, np.where(np.isinf(nu), 1e9, nu)))
                    return bool((z <= cj).all())
                cov_t.append(cov(5.0)); cov_n.append(bool((z <= c).all()))
                cov_f2.append(cov(2.0)); cov_f10.append(cov(10.0))
            nu3 = np.where(np.isinf(K), np.inf, 2 * K / (1 - np.minimum(K / np.maximum(m, 1), 0.999999)))
            f3w.append(bool((nu3 < 5).any()))
        const = ok.constant.to_numpy(); refused = ok.refused.to_numpy()
        cov_t = np.array(cov_t); f3w = np.array(f3w)
        n_err = int(d.error.notna().sum())
        def line(tag, cov):
            cov = np.asarray(cov) & ~const  # a constant-cell fit counts not covered (plan 2.5)
            k = int(cov.sum()); k_all = k  # errors count not covered too
            print(f'  {tag:44s} {k_all / R:.4f}  pass at R=4,000 {pass_probability(k_all, R, 4000):.3f}'
                  f'  R=6,000 {pass_probability(k_all, R, 6000):.3f}')
            return k_all
        print(f'{out}: R {R}, errors {n_err}, constant-cell fits {const.mean():.4f}, '
              f'refused logit bands {refused.mean():.4f}, Fix-3-withheld member {f3w.mean():.4f}, '
              f'median min_j Kish {np.median([min(k) for k in ok.kish]):.1f}, '
              f'share min_j Kish < 5 {np.mean([min(k) < 5 for k in ok.kish]):.3f}')
        print(f'  t band without the constant-cell rule        {np.mean(cov_t):.4f}')
        line('normal band, constant cells not covered', cov_n)
        line('t band max(Kish,5), constant cells not covered', cov_t)
        line('t band floor 2 (diagnostic)', cov_f2)
        line('t band floor 10 (diagnostic)', cov_f10)


if __name__ == '__main__':
    if sys.argv[1] == '--read':
        read(sys.argv[2:])
    else:
        fit_many(int(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
