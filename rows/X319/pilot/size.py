"""Study-law readings and what they predict for the gates of plan section 5. usage: size.py [md]"""
import sys, glob, re, numpy as np, pandas as pd; from scipy import stats
rng = np.random.default_rng(3)
def load(d):
    G = {}
    for f in glob.glob(d+'/*.parquet'):
        x = pd.read_parquet(f)
        if x.r.nunique() < 100: continue  # smoke runs
        G.setdefault(re.sub(r'_\d+\.parquet', '', f.split('/')[-1]), []).append(x)
    return {k: pd.concat(v) for k, v in G.items()}
def band(R, lo, hi):
    k = np.arange(int(.85*R), R+1); L = stats.beta.ppf(.005, k, R-k+1); U = np.where(k < R, stats.beta.ppf(.995, k+1, np.maximum(R-k, 1)), 1.); ok = (L >= lo) & (U <= hi); return k[ok].min(), k[ok].max()
def pred(c, m, R, lo=.94, hi=.97):
    t = rng.beta(c*m+.5, (1-c)*m+.5, 4000); a, b = band(R, lo, hi); return np.mean(stats.binom.cdf(b, R, t)-stats.binom.cdf(a-1, R, t))
D = load('out2'); J = {k: v for k, v in D.items() if ((v.k == 'joint') & (v.df > 0)).any()}; miss = {60000: 0, 200000: 0}
print("| cell | result | fits | today: coverage, SE/SD | rule: coverage, SE/SD | median df | width ratio | passes at 60,000 | at 200,000 |\n"+"| --- "*9+"|")
for g in sorted(D):
    for k, x in D[g].groupby('k', sort=False):
        if '(intercept)' in k or k == "joint": continue
        d = np.where(x.d+1 >= 39.5, np.inf, x.d); t = x.psi.mean(); sd = x.psi.std(); D0 = np.maximum(np.minimum(x['df'].fillna(np.inf).astype(float), d), 1); h = stats.t.ppf(.975, D0)*x.se2
        c = lambda l, u: ((l <= t) & (t <= u)).mean(); q = lambda s: np.sqrt((s**2).mean())/sd; cov = c(x.psi-h, x.psi+h); thin = "V" in k or "R]" in k or k == "point"
        P = [pred(cov, len(x), R, .94, 1.0 if g == "packed_ratio" else .97) for R in (60000, 200000)] if thin and re.match("rows|packed", g) and g != "rows_ratio" and not (g=="packed_weighted" and k=="point") else [np.nan]*2
        if P[0] == P[0]: miss[60000] += 1-P[0]; miss[200000] += 1-P[1]
        k2 = re.sub('.*\\[(.*)\\]', r'\1', k); print(f"| `{g}` | {'curve point' if k == 'point' else k2} | {len(x)} | {c(x.lo, x.hi):.3f}, {q(x.se):.3f} | {cov:.3f}, {q(x.se2):.3f} | {x.d.median():.1f} | {(h/((x.hi-x.lo)/2)).mean():.3f} | {P[0]:.2f} | {P[1]:.2f} |".replace("nan", "-"))
print("\nsum of misses", {k: round(v, 2) for k, v in miss.items()})
print("\n| cell | fits | median eta | rejects with eta d/(d+1) | with the smallest d | chi-square |\n"+"| --- "*6+"|")
for g in sorted(J):
    A = J[g]; x = A[A.k == "joint"]; K = A[A.k.str.contains("V]", regex=False)].d.to_numpy(); a, b, c, u, v = (x[z].to_numpy() for z in ("se", "lo", "hi", "plain", "se2")); u, v = u-u.mean(), v-v.mean(); T = (c*u*u-2*b*u*v+a*v*v)/(a*c-b*b)
    F = lambda e: np.mean(T*(e-1)/(2*e) > stats.f.ppf(.95, 2, e-1)); e = x.df.to_numpy()*K/(K+1); print(f"| `{g}` | {len(x)} | {np.median(e):.1f} | {F(e):.3f} | {F(np.maximum(x.d.to_numpy(), 1.1)):.3f} | {np.mean(T > stats.chi2.ppf(.95, 2)):.3f} |")
