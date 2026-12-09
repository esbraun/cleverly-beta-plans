import json, numpy as np
from scipy.stats import norm, binom, beta as Beta
from tests.studies import stratified_alternating_law as law
D = "/tmp/claude-0/-home-user/82527caa-359b-5aaf-b864-f549ed39ef20/scratchpad/f2n/"
NAMES = {"msm[(intercept)]": "marg int", "msm[a]": "marg a"}
for s in (0, 1, 2):
    NAMES[f"msm[(intercept)][V={s}]"] = f"v{s} int"; NAMES[f"msm[a][V={s}]"] = f"v{s} a"
rows = []
for f in ("i8000.jsonl", "i8000t1.jsonl", "i8000t2.jsonl"):
    rows += [json.loads(l) for l in open(D + f)]
rows.sort(key=lambda r: r["r"]); assert len({r["r"] for r in rows}) == len(rows)
pair = [r for r in rows if "hazard" in r]
truth = law.l2_truths("identity"); RT = 3200; RG = np.random.default_rng(11)
def cp(k, R, cl=0.99):
    a = (1 - cl) / 2
    return (0.0 if k == 0 else Beta.ppf(a, k, R - k + 1)), (1.0 if k == R else Beta.ppf(1 - a, k + 1, R - k))
OK = [k for k in range(2900, RT + 1) if 0.92 <= cp(k, RT)[0] and cp(k, RT)[1] <= 0.98]; KLO, KHI = OK[0], OK[-1]
p_cov = lambda c: binom.cdf(KHI, RT, c) - binom.cdf(KLO - 1, RT, c)
sdr = 1 / np.sqrt(2 * (RT - 1))
p_rat = lambda r: norm.cdf((1.037 - r) / (r * sdr)) - norm.cdf((0.963 - r) / (r * sdr))
def ser(x, i): return x[i, 1].mean() / x[i, 0].std(ddof=1)
def bse(fn, n, B=2000): return np.std([fn(RG.integers(0, n, n)) for _ in range(B)])
print(f"logit n=8000: true-density arm R={len(rows)} (r={rows[0]['r']}..{rows[-1]['r']}), hazard arm paired R={len(pair)}")
print(f"sec/fit: true {np.median([r['trueg']['sec'] for r in rows]):.1f}, hazard {np.median([r['hazard']['sec'] for r in pair]):.1f}; coverage acceptance at R=3200: {KLO}..{KHI} of {RT}")
print(f"{'cell':9s} | {'TRUE cov':>8s} {'SEr (MCSE)':>14s} {'P':>6s} | {'HAZ cov':>7s} {'SEr (MCSE)':>14s} {'P raw':>6s} | {'relcal (MCSE)':>15s} {'paired SEr':>10s} {'P paired':>8s} | {'true SEr r<150':>14s} {'r>=150':>7s}")
Pt, Ph, Pp = [], [], []
for k, lab in NAMES.items():
    g = np.array([r["trueg"][k][:2] for r in rows]); t = truth[k]; N = len(g)
    h = np.array([r["hazard"][k][:2] for r in pair]); gp = np.array([r["trueg"][k][:2] for r in pair]); M = len(h)
    ct = np.mean(np.abs(g[:, 0] - t) <= 1.96 * g[:, 1]); ch = np.mean(np.abs(h[:, 0] - t) <= 1.96 * h[:, 1])
    st, sh = ser(g, np.arange(N)), ser(h, np.arange(M))
    rc_f = lambda i: ser(h, i) / ser(gp, i); rc = rc_f(np.arange(M))
    early = np.array([r["r"] < 150 for r in rows])
    pt = p_rat(st) * p_cov(ct); ph = p_rat(sh) * p_cov(ch)
    sp = st * rc; pp = p_rat(sp) * p_cov(2 * norm.cdf(norm.ppf((1 + ct) / 2) * rc) - 1)
    Pt.append(pt); Ph.append(ph); Pp.append(pp)
    print(f"{lab:9s} | {ct:8.3f} {st:6.3f} ({bse(lambda i: ser(g, i), N):.3f}) {pt:6.3f} | {ch:7.3f} {sh:6.3f} ({bse(lambda i: ser(h, i), M):.3f}) {ph:6.3f} | {rc:6.3f} ({bse(rc_f, M):.4f}) {sp:10.3f} {pp:8.3f} | {ser(g, np.flatnonzero(early)):14.3f} {ser(g, np.flatnonzero(~early)):7.3f}")
print(f"joint (product over 8 cells): true arm {np.prod(Pt):.3f}, hazard raw {np.prod(Ph):.3f}, paired {np.prod(Pp):.3f}")
zt = np.array([[(r["trueg"][k][0] - truth[k]) / r["trueg"][k][1] for k in NAMES] for r in rows])
print(f"pooled true arm: sd z {zt.std(ddof=1):.3f}, cov {np.mean(np.abs(zt) <= 1.96):.4f}; slopes only sd z {zt[:, 1::2].std(ddof=1):.3f}; intercepts {zt[:, 0::2].std(ddof=1):.3f}")
