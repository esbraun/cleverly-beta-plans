import json, sys, numpy as np
from scipy.stats import norm, beta as Beta, t as T
from tests.studies import stratified_alternating_law as law
D = "/tmp/claude-0/-home-user/82527caa-359b-5aaf-b864-f549ed39ef20/scratchpad/f2n/"
NAMES = {"msm[(intercept)]": "marg int", "msm[a]": "marg a"}
for s in (0, 1, 2):
    NAMES[f"msm[(intercept)][V={s}]"] = f"v{s} int"; NAMES[f"msm[a][V={s}]"] = f"v{s} a"
RG = np.random.default_rng(7)
RT = 3200
# Clopper-Pearson 99% acceptance region of the coverage count at R = 3,200
def cp(k, R, cl=0.99):
    a = (1 - cl) / 2
    lo = 0.0 if k == 0 else Beta.ppf(a, k, R - k + 1); hi = 1.0 if k == R else Beta.ppf(1 - a, k + 1, R - k)
    return lo, hi
OK = np.array([0.92 <= cp(k, RT)[0] and cp(k, RT)[1] <= 0.98 for k in range(RT + 1)])
KLO, KHI = np.flatnonzero(OK)[[0, -1]]
SE_LO, SE_HI = 0.963, 1.037

def p_cov(c):  # P(count in acceptance) with count ~ Binomial(RT, c)
    from scipy.stats import binom
    return binom.cdf(KHI, RT, c) - binom.cdf(KLO - 1, RT, c)
def p_ratio(r, sd):
    return norm.cdf((SE_HI - r) / sd) - norm.cdf((SE_LO - r) / sd)

def boot(fn, n, B=2000):
    vals = [fn(RG.integers(0, n, n)) for _ in range(B)]
    return np.percentile(vals, [2.5, 97.5])

def paired(link, n, f):
    rows = [json.loads(l) for l in open(D + f)]
    truth = law.l2_truths(link); R = len(rows)
    sec = np.array([r["hazard"]["sec"] for r in rows]); sect = np.array([r["trueg"]["sec"] for r in rows])
    hf = [h for r in rows for h in r["hfits"]]
    print(f"\n=== {link} n={n}: R={R} paired; bins {sorted(set(r['bins'] for r in rows))[0]}-{sorted(set(r['bins'] for r in rows))[-1]}; "
          f"sec/fit median {np.median(sec):.1f} (true-density arm {np.median(sect):.1f}); hazard ML fits {len(hf)}, converged {sum(h['conv'] for h in hf)}, "
          f"iters {min(h['nit'] for h in hf)}-{max(h['nit'] for h in hf)}, max|grad| {max(h['grad'] for h in hf):.1e}, ML time median {np.median([h['sec'] for h in hf]):.2f}s; "
          f"max quad shift {max(abs(r['hazard']['shift'] or 0) for r in rows):.1e}")
    c = np.array([h["coef"] for h in hf]); c[:, -1] = np.exp(c[:, -1])
    print("   coef mean (b0,bW,bV,s):", c.mean(0).round(4), "sd", c.std(0).round(4))
    hdr = f"{'cell':9s} {'cov_h':>6s} {'SEr_h':>6s} {'cov_t':>6s} {'SEr_t':>6s} {'SE_h/SE_t [95%]':>22s} {'SD_h/SD_t [95%]':>22s} {'relcal [95%]':>22s} {'bias_h/SD':>9s} | {'P(raw)':>6s} {'P(paired)':>9s}"
    print(hdr)
    pr, pp = [], []
    for k, lab in NAMES.items():
        h = np.array([r["hazard"][k][:2] for r in rows]); g = np.array([r["trueg"][k][:2] for r in rows]); t = truth[k]
        cov_h = np.mean(np.abs(h[:, 0] - t) <= 1.96 * h[:, 1]); cov_t = np.mean(np.abs(g[:, 0] - t) <= 1.96 * g[:, 1])
        ser_h = h[:, 1].mean() / h[:, 0].std(ddof=1); ser_t = g[:, 1].mean() / g[:, 0].std(ddof=1)
        f_se = lambda i: h[i, 1].mean() / g[i, 1].mean()
        f_sd = lambda i: h[i, 0].std(ddof=1) / g[i, 0].std(ddof=1)
        f_rc = lambda i: f_se(i) / f_sd(i)
        a, b, rc = f_se(np.arange(R)), f_sd(np.arange(R)), f_rc(np.arange(R))
        ca, cb, cr = boot(f_se, R), boot(f_sd, R), boot(f_rc, R)
        sd_r = 1 / np.sqrt(2 * (RT - 1))
        P_raw = p_ratio(ser_h, ser_h * sd_r) * p_cov(cov_h)
        # paired plug-in: true-density arm taken as calibrated, hazard arm's ratio = relcal
        P_pair = p_ratio(rc, rc * sd_r) * p_cov(2 * norm.cdf(1.96 * rc) - 1)
        pr.append(P_raw); pp.append(P_pair)
        print(f"{lab:9s} {cov_h:6.3f} {ser_h:6.3f} {cov_t:6.3f} {ser_t:6.3f} {a:6.3f} [{ca[0]:.3f},{ca[1]:.3f}] {b:6.3f} [{cb[0]:.3f},{cb[1]:.3f}] {rc:6.3f} [{cr[0]:.3f},{cr[1]:.3f}] {(h[:,0].mean()-t)/h[:,0].std(ddof=1):+9.3f} | {P_raw:6.3f} {P_pair:9.3f}")
    zs = np.array([[(r["hazard"][k][0] - truth[k]) / r["hazard"][k][1] for k in NAMES] for r in rows])
    zt = np.array([[(r["trueg"][k][0] - truth[k]) / r["trueg"][k][1] for k in NAMES] for r in rows])
    print(f"pooled: hazard sd z {zs.std(ddof=1):.3f} cov {np.mean(np.abs(zs)<=1.96):.3f} | true-density sd z {zt.std(ddof=1):.3f} cov {np.mean(np.abs(zt)<=1.96):.3f}")
    print(f"8-cell joint pass (product): raw {np.prod(pr):.3f}, paired {np.prod(pp):.3f}")
    print("density: per (W,V) cell, mean over fits [worst fit]: TV to binned truth; max|log ph/pt| over bins in [-1.55,1.55]; node ratio ghat/g0 min,max; mean|log| at nodes")
    for cell in [f"w{a}v{b}" for b in (0, 1, 2) for a in (0, 1, 2)]:
        d = [r["derr"][cell] for r in rows if cell in r["derr"]]
        g = lambda key, f=np.mean: f([x[key] for x in d])
        print(f"  {cell} m~{g('m'):5.0f}: TV {g('tv'):.4f} [{g('tv',np.max):.4f}]  bin max|log| {g('bin_maxabslog'):.3f} [{g('bin_maxabslog',np.max):.3f}]  node min {g('node_min'):.3f} [{g('node_min',np.min):.3f}] max {g('node_max'):.3f} [{g('node_max',np.max):.3f}]  node mean|log| {g('node_mean_abslog'):.4f}")
    for s in ("v0", "v1", "v2"):
        d = [r["derr"][s] for r in rows]
        print(f"  {s}: 1/g-weighted mean|log ghat/g0| at observed doses {np.mean([x['obs_wmean_abslog'] for x in d]):.4f}, min ratio worst {min(x['obs_min'] for x in d):.3f}, max worst {max(x['obs_max'] for x in d):.3f}")

def wrong(link, f, RR=1200):
    rows = [json.loads(l) for l in open(D + f)]; R = len(rows)
    hf = [h for r in rows for h in r["hfits"]]
    print(f"\n=== wrong outcome (A, W), {link} n=2000: R={R}, sec/fit median {np.median([r['sec'] for r in rows]):.1f}, ML converged {sum(h[0] for h in hf)}/{len(hf)}")
    hw = T.ppf(0.995, RR - 1) / np.sqrt(RR); edge = 0.25 - hw
    print(f"rule at R={RR}: pass iff |bias/SD| <= {edge:.4f}; control passes iff |bias/SD| >= {0.25 + hw:.4f}")
    print(f"{'cell':9s} {'TMLE bias/SD [95%]':>24s} {'cov':>6s} {'SEr':>6s} {'P(pass)':>8s} {'P@CI':>6s} | {'rem/SD':>7s} {'P@rem':>6s} | {'proj bias/SD':>12s} {'P(ctl pass)':>11s}")
    for k, lab in NAMES.items():
        e = np.array([r[k]["est"] for r in rows]); se = np.array([r[k]["se"] for r in rows])
        rem = np.array([r[k]["rem"] for r in rows]); pj = np.array([r[k]["proj"] for r in rows])
        sd = e.std(ddof=1); b = e.mean() / sd
        ci = boot(lambda i: e[i].mean() / e[i].std(ddof=1), R)
        P = norm.cdf((edge - b) * np.sqrt(RR)) - norm.cdf((-edge - b) * np.sqrt(RR))
        bp = pj.mean() / pj.std(ddof=1)
        Pc = norm.cdf((abs(bp) - 0.25 - hw) * np.sqrt(RR))
        br = rem.mean() / sd; Pr = norm.cdf((edge - br) * np.sqrt(RR)) - norm.cdf((-edge - br) * np.sqrt(RR))
        Plo = min(norm.cdf((edge - x) * np.sqrt(RR)) - norm.cdf((-edge - x) * np.sqrt(RR)) for x in ci)
        print(f"{lab:9s} {b:+8.3f} [{ci[0]:+.3f},{ci[1]:+.3f}] {np.mean(np.abs(e)<=1.96*se):6.3f} {se.mean()/sd:6.3f} {P:8.3f} {Plo:6.3f} | {rem.mean()/sd:+7.3f} {Pr:6.3f} | {bp:+12.3f} {Pc:11.3f}  (proj bias/TMLE SD {pj.mean()/sd:+.2f})")

if __name__ == "__main__":
    import os
    for link, n, f in (("logit", 8000, "l8000.jsonl"), ("identity", 8000, "i8000.jsonl"), ("logit", 2000, "l2000.jsonl"), ("identity", 2000, "i2000.jsonl")):
        if os.path.exists(D + f) and os.path.getsize(D + f): paired(link, n, f)
    for link, f in (("logit", "wl.jsonl"), ("identity", "wi.jsonl")):
        if os.path.exists(D + f) and os.path.getsize(D + f): wrong(link, f)
