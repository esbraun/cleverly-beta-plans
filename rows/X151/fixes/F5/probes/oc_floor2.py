"""X151-F5 confirmation items 1-6: operating characteristics of plan rev 4 (no fits).

Extends `oc_floor.py` (rev 3). What changes:

Part A. The rev 3 D3 cells plus the higher rungs of confirmation item 2 (k = 30 lo 0.10 and 0.12,
smooth (0.04, 4), ATT ladder hi 0.6, a weighted cell at lo 0.16 and a 3-arm cell with arm 2 at
0.12 in the low clusters). Prints count quantiles, the routed set (p1 >= 450), which cells meet the
calibration selection kappa p10 >= 1.5F at each candidate, the boundary cells and their supported
shares, and the re-tuned control 4 law (item 3).
Part B. The floor rule with the rule 1 SE-ratio p-value taken from the per-bin bootstrap SE of
r = mean(se)/sd(psi) (item 4), and rule 2 with its unresolved branch (item 5): a candidate is
`pass`, `fail` or `unresolved` (some group pools under 400 boundary replicates, or no group has
any). Replicates are drawn once per simulated D3 run and binned at every candidate, so the
candidates are read on the same replicates. psi ~ standardized t(df) (normal when df = inf),
se = ratio * sd * (1 + 0.15 z). The bootstrap SE is computed by its influence-function
(delta-method) equivalent, sd(IF)/sqrt(n) with IF = r * ((se - mean se)/mean se
- ((psi - mean psi)^2 - var psi) / (2 var psi)); part C checks it against a real bootstrap.
Part B3. False-fail rate at a calibrated floor (every bin at coverage 0.95, SE ratio 1.00) of the
rev 3 fixed-spread test (sd 0.75/sqrt(n)) and of the bootstrap test, for normal, t(7.5) (sd of r
about 1.3 x the assumed) and t(5) psi.
Part C. Boundary fallback sized in supported replicates (item 1), with a Jeffreys predictive
from the D3 boundary reading; control 4 power (item 3); SuperLearner detector on supported
replicates and its family false-flag rate (item 6); IF-vs-bootstrap check.

Usage: python oc_floor2.py [SIMS]   (default 1000 simulated D3 runs per scenario)
"""
import sys
import numpy as np
from scipy.special import expit, logit
from scipy.stats import beta, binom, norm

SIMS = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
R, N, B = 2000, 2000, 0.0147
rng = np.random.default_rng(20261210)
CL = np.repeat(np.arange(100), 20)
REGULAR, EXTENDED = (60, 80, 100, 120, 150), (200, 300)
CANDS = REGULAR + EXTENDED
ALPHA = 0.01


def kish_rows(h, m):
    hm = np.where(m, h, 0.0)
    return hm.sum(1) ** 2 / (hm ** 2).sum(1)


def high_mask(k):
    hv = np.zeros((R, 100), bool)
    for r in range(R):
        hv[r, rng.permutation(100)[:k]] = True
    return hv[:, CL]


def mix_g(k, hi, lo):
    hr = high_mask(k)
    return np.where(hr, hi, lo), hr


def binary_counts(g, w=None):
    A = rng.random(g.shape) < g
    w = np.ones_like(g) if w is None else w
    gb = np.clip(g, B, 1 - B)
    return kish_rows(w / gb, A), kish_rows(w / (1 - gb), ~A), kish_rows(w * gb / (1 - gb), ~A), A, gb


cells, NEW = {}, set()
FITTED = {0.01: 38.6, 0.02: 57.4, 0.03: 83.6, 0.04: 109.2, 0.05: 134.7}
ratio05 = None
for lo in (0.05, 0.01, 0.02, 0.03, 0.04, 0.07, 0.10, 0.12):
    tr, co, att, _, _ = binary_counts(mix_g(30, 0.9, lo)[0])
    if lo == 0.05:
        ratio05 = FITTED[0.05] / np.median(tr)
    tr = tr * (FITTED[lo] / np.median(tr) if lo in FITTED else ratio05)
    for idk in ("id", "noid"):
        e = {"ATE": np.minimum(tr, co), "EY1": tr, "EY0": co}
        if idk == "noid":
            e["ATT"] = att
        cells[f"L{lo}_{idk}"] = e
        if lo >= 0.10:
            NEW.add(f"L{lo}_{idk}")
tr, co, att, _, _ = binary_counts(mix_g(6, 0.9, 0.02)[0])
cells["mix6_id"] = {"ATE": np.minimum(tr, co)}
cells["mix6_noid"] = {"ATE": np.minimum(tr, co), "EY1": tr, "EY0": co, "ATT": att}
for k, hi, ids in ((30, 0.85, ("id", "noid")), (30, 0.8, ("id", "noid")), (30, 0.7, ("id", "noid")),
                   (15, 0.8, ("noid",)), (30, 0.6, ("noid",))):
    tr, co, att, _, _ = binary_counts(mix_g(k, hi, 0.02)[0])
    for idk in ids:
        e = {"ATE": np.minimum(tr, co), "EY1": tr, "EY0": co}
        if idk == "noid":
            e["ATT"] = att
        cells[f"ATT{k}_{hi}_{idk}"] = e
        if hi == 0.6:
            NEW.add(f"ATT{k}_{hi}_{idk}")
for gmin, b in ((0.01, 2), (0.01, 4), (0.02, 2), (0.02, 3), (0.02, 4), (0.03, 3), (0.04, 4)):
    g = expit(logit(gmin) + b * norm.cdf(rng.normal(size=(R, N))))
    tr, co, att, _, _ = binary_counts(g)
    cells[f"S{gmin}_{b}"] = {"ATE": np.minimum(tr, co), "EY1": tr, "EY0": co, "ATT": att}
    if (gmin, b) == (0.04, 4):
        NEW.add(f"S{gmin}_{b}")
for gmin, b in ((0.01, 3), (0.02, 2), (0.02, 3), (0.03, 3)):
    g = expit(logit(1 - gmin) - b * norm.cdf(rng.normal(size=(R, N))))
    tr, co, att, _, _ = binary_counts(g)
    cells[f"SATT{gmin}_{b}"] = {"ATE": np.minimum(tr, co), "EY1": tr, "EY0": co, "ATT": att}


def weighted(lo, sig, fac):
    g, hr = mix_g(30, 0.9, lo)
    w = np.exp(sig * rng.normal(size=(R, N))) * np.where(hr, 1.0, fac)
    w /= w.mean(1, keepdims=True)
    trw, cow, _, A, gb = binary_counts(g, w)
    return trw, cow, kish_rows(1 / gb, A)


trw, cow, tru = weighted(0.05, 0.5, 1.5)
cells["W"] = {"ATE": np.minimum(trw, cow), "EY1": trw, "EY0": cow}
W_TRU, W_TRW = tru, trw
trw, cow, _ = weighted(0.16, 0.5, 1.5)
cells["W0.16"] = {"ATE": np.minimum(trw, cow), "EY1": trw, "EY0": cow}
NEW.add("W0.16")


def three_arm(p_low):
    hr = high_mask(30)
    p2 = np.where(hr, 0.2, p_low); p1 = (1 - p2) / 2; u = rng.random(p2.shape)
    A3 = np.where(u < p2, 2, np.where(u < p2 + p1, 1, 0))
    k2, k1, k0 = (kish_rows(1 / np.maximum(p, B), A3 == a) for p, a in ((p2, 2), (p1, 1), (p1, 0)))
    return {"EY[2]": k2, "EY[1]": k1, "EY[0]": k0, "ATE[2v0]": np.minimum(k2, k0), "ATE[1v0]": np.minimum(k1, k0)}


cells["A3"] = three_arm(0.03)
cells["A3_0.12"] = three_arm(0.12)
NEW.add("A3_0.12")
GROUP = {"ATE": "contrast", "ATE[2v0]": "contrast", "ATE[1v0]": "contrast", "EY1": "arm mean", "EY0": "arm mean",
         "EY[2]": "arm mean", "EY[1]": "arm mean", "EY[0]": "arm mean", "ATT": "ATT"}

print("A. Bounding counts (median, p1, p10, p90, p99); new rev 4 cells marked *; routed when p1 >= 450")
gated, routed = [], []
for c, es in cells.items():
    for e, k in es.items():
        q = np.percentile(k, [50, 1, 10, 90, 99])
        tag = "routed" if q[1] >= 450 else "gated"
        (routed if tag == "routed" else gated).append((c, e))
        if c in NEW:
            print(f"  *{c:15s} {e:9s} " + " ".join(f"{x:7.1f}" for x in q) + f"  {tag}")
print(f"  cells {len(cells)}; cell-estimands: gated {len(gated)}, routed {len(routed)}")
print("  routed among the new cells: " + ", ".join(f"{c}:{e}" for c, e in routed if c in NEW))

print("\nA2. Calibration selection: cell-estimands with kappa p10 >= 1.5F (routed ones excluded)")
FAM = lambda c: ("ladder" if c.startswith("L") else "smooth" if c.startswith("S") and not c.startswith("SATT")
                 else "mirror" if c.startswith("SATT") else "ATT ladder" if c.startswith("ATT")
                 else "weighted" if c.startswith("W") else "3-arm" if c.startswith("A3") else "mix")
for F in CANDS:
    by = {}
    for c, e in gated:
        if np.percentile(cells[c][e], 10) >= 1.5 * F:
            by.setdefault(f"{FAM(c)}/{GROUP[e]}", set()).add(c)
    print(f"  F={F}: " + "; ".join(f"{k}: {sorted(v)}" for k, v in sorted(by.items())) if by else f"  F={F}: none")

print("\nA3. Boundary cells: per family, the smallest-median cell whose D3 supported share (kappa >= F) is at least 0.5;"
      " R to reach 4000 and 8000 supported replicates (steps of 400); the next cell up is the fallback")
BFAM = {"ladder (x id, no id)": [(c, "EY1") for c in cells if c.startswith("L") and c.endswith("noid")],
        "smooth": [(c, "EY1") for c in cells if c.startswith("S0")],
        "ATT ladder or mirror": [(c, "ATT") for c in cells if (c.startswith("ATT") or c.startswith("SATT")) and "ATT" in cells[c]]}
BOUND = {}
r400 = lambda n, s: int(np.ceil(n / s / 400) * 400)
for F in REGULAR:
    row = []
    for fam, ces in BFAM.items():
        ok = sorted([ce for ce in ces if np.mean(cells[ce[0]][ce[1]] >= F) >= 0.5], key=lambda ce: np.median(cells[ce[0]][ce[1]]))
        c, e = ok[0]
        s = np.mean(cells[c][e] >= F)
        s2 = np.mean(cells[ok[1][0]][ok[1][1]] >= F) if len(ok) > 1 else float("nan")
        BOUND.setdefault(F, []).append((fam, s, s2))
        row.append(f"{fam}: {c} median {np.median(cells[c][e]):.0f} share {s:.2f} R {r400(4000, s)}/{r400(8000, s)}"
                   + (f" (next {ok[1][0]} share {s2:.2f} R {r400(8000, s2)})" if len(ok) > 1 else ""))
    print(f"  F={F}: " + "; ".join(row))

print("\nA4. Control 4 (sampling weights ignored), weight law w = exp(sig z) x fac in low clusters, mean 1, mix30 lo 0.05")
CTRL = {}
for sig, fac in ((0.5, 1.5), (0.5, 2.0), (0.7, 3.0), (0.8, 2.0)):
    trw, _, tru = weighted(0.05, sig, fac)
    CTRL[(sig, fac)] = (trw, tru)
    q = np.percentile(trw, [50, 10, 90])
    line = f"  sig {sig} fac {fac}: w/g median {q[0]:.1f} (p10 {q[1]:.1f}, p90 {q[2]:.1f}); 1/g p10 {np.percentile(tru, 10):.1f}; " \
           f"count ratio 1/g over w/g, median {np.median(tru / trw):.2f}"
    for F in (100,):
        mut = tru >= F
        line += f"; F={F}: mutation-supported share {mut.mean():.3f}, their w/g median {np.median(trw[mut]) / F:.2f}F, " \
                f"share with w/g >= F {np.mean(mut & (trw >= F)):.3f}"
    print(line)


def bins_for(F, k):
    edges = [F]
    while edges[-1] <= k.max():
        edges.append(edges[-1] * 1.5)
    return np.digitize(k, edges) - 1, len(edges) - 1


def cov_flat(p, r):
    return lambda kap: (np.full(kap.shape, p), np.full(kap.shape, r))


def cov_ramp(c0, c1, plo=0.93, phi=0.95, rlo=0.92, rhi=1.0):
    def f(kap):
        t = np.clip((kap - c0) / (c1 - c0), 0, 1)
        return plo + t * (phi - plo), rlo + t * (rhi - rlo)
    return f


def draw_psi(gen, shape, df):
    if np.isinf(df):
        return gen.standard_normal(shape)
    return gen.standard_t(df, shape) / np.sqrt(df / (df - 2))


def run_rule(model, df, sims, seed, tests=("boot",)):
    """Simulate `sims` D3 runs. Returns {test: {F: outcome array}}, outcome 0 pass, 1 fail, 2 unresolved."""
    gen = np.random.default_rng(seed)
    pv = {t: {F: [] for F in CANDS} for t in tests}
    pooled = {F: {} for F in CANDS}
    for c, e in gated:
        k = cells[c][e]
        pc, rr = model(k)
        cover = gen.random((sims, R)) < pc
        psi = draw_psi(gen, (sims, R), df)
        se = rr * (1 + 0.15 * gen.standard_normal((sims, R)))
        for F in CANDS:
            idx, nb = bins_for(F, k)
            for b in range(nb):
                sel = idx == b
                n = int(sel.sum())
                if n == 0:
                    continue
                x = cover[:, sel].sum(1)
                if b == 0:
                    a = pooled[F].setdefault(GROUP[e], [np.zeros(sims), 0]); a[0] = a[0] + x; a[1] += n
                if n < 200:
                    continue
                p_cov = binom.cdf(x, n, 0.95)
                ps, ss = psi[:, sel], se[:, sel]
                mse, vps = ss.mean(1), ps.var(1, ddof=1)
                r = mse / np.sqrt(vps)
                for t in tests:
                    pv[t][F].append(p_cov)
                    if t == "fixed":
                        sd = 0.75 / np.sqrt(n)
                    else:
                        IF = r[:, None] * ((ss - mse[:, None]) / mse[:, None]
                                           - ((ps - ps.mean(1, keepdims=True)) ** 2 - vps[:, None]) / (2 * vps[:, None]))
                        sd = IF.std(1, ddof=1) / np.sqrt(n)
                    pv[t][F].append(norm.cdf((r - 0.96) / sd))
    out = {t: {} for t in tests}
    for t in tests:
        for F in CANDS:
            P = np.array(pv[t][F]).T if pv[t][F] else np.ones((sims, 0))
            m = P.shape[1]
            fail = (P.min(1) < ALPHA / m) if m else np.zeros(sims, bool)
            unres = np.zeros(sims, bool)
            for g in ("contrast", "arm mean", "ATT"):
                if g not in pooled[F] or pooled[F][g][1] < 400:
                    unres |= True
                    continue
                x, n = pooled[F][g]
                lo_ = beta.ppf(0.005, x, n - x + 1)
                fail |= (lo_ < 0.92) | (x / n < 0.935)
            o = np.where(fail, 1, np.where(unres, 2, 0))
            out[t][F] = (o, m, {g: v[1] for g, v in pooled[F].items()})
    return out


def select(out):
    """Rule: first candidate (regular, then extended) that does not fail; unresolved there -> review."""
    sims = len(next(iter(out.values()))[0])
    res = np.full(sims, "none", dtype=object)
    done = np.zeros(sims, bool)
    for F in CANDS:
        o = out[F][0]
        take = (~done) & (o != 1)
        res[take & (o == 0)] = str(F)
        res[take & (o == 2)] = f"review@{F}"
        done |= take
    v, c = np.unique(res.astype(str), return_counts=True)
    return ", ".join(f"{a}: {b / sims:.3f}" for a, b in zip(v, c))


print("\nB. Rev 4 rule (Holm over bins >= 200: exact binomial coverage p and bootstrap-SE SE-ratio p, alpha 0.01;"
      " rule 2 pooled boundary per group, n >= 400 else unresolved). Outcome shares pass / fail / unresolved")
for label, model in (("flat 0.95, SE ratio 1.00", cov_flat(0.95, 1.0)), ("flat 0.945, SE ratio 0.98", cov_flat(0.945, 0.98))):
    out = run_rule(model, np.inf, SIMS, 11)["boot"]
    print(f"  {label}, normal psi:")
    for F in CANDS:
        o, m, pn = out[F]
        print(f"    F={F}: pass {np.mean(o == 0):.3f} fail {np.mean(o == 1):.3f} unresolved {np.mean(o == 2):.3f}"
              f" (tests {m}; pooled boundary n {pn})")
    print(f"    selection: {select(out)}")
for label, model in (("ramp 0.93 below 85 -> 0.95 at 110 (SE 0.92 -> 1.00)", cov_ramp(85, 110)),
                     ("ramp 0.93 below 120 -> 0.95 at 150", cov_ramp(120, 150)),
                     ("ramp 0.93 below 85 -> 0.945 at 110, SE 0.92 -> 0.98", cov_ramp(85, 110, phi=0.945, rhi=0.98)),
                     ("ramp 0.93 below 150 -> 0.95 at 200", cov_ramp(150, 200))):
    out = run_rule(model, np.inf, SIMS, 12)["boot"]
    print(f"  {label}: selected {select(out)}")

print("\nB3. False fail of rule 1+2 at a calibrated floor (every bin 0.95, SE ratio 1.00): fixed-spread vs bootstrap SE-ratio test")
for df, lab in ((np.inf, "normal"), (7.5, "t(7.5), sd of r about 1.3x"), (5.0, "t(5)")):
    out = run_rule(cov_flat(0.95, 1.0), df, SIMS, 13, tests=("fixed", "boot"))
    for t in ("fixed", "boot"):
        print(f"  {lab:28s} {t:5s}: " + ", ".join(f"F={F} {np.mean(out[t][F][0] == 1):.3f}" for F in REGULAR))

print("\nC1. Boundary fallback, sized in supported replicates")


def pass_curve(n, ps):
    xs = np.arange(n + 1)
    xmin = xs[beta.ppf(0.005, np.maximum(xs, 1e-9), n - xs + 1) >= 0.92][0]
    return 1 - binom.cdf(xmin - 1, n, ps)


for n in (2000, 4000, 8000, 12000):
    print(f"  supported n={n}: pass at 0.95 {pass_curve(n, .95):.4f}, 0.945 {pass_curve(n, .945):.4f}, "
          f"0.94 {pass_curve(n, .94):.4f}, 0.935 {pass_curve(n, .935):.4f}")
pg = np.linspace(0.85, 0.999, 3000)
curves = {n: pass_curve(n, pg) for n in (2000, 4000, 6000, 8000)}
for share in (0.5, 0.7, 0.9):
    nd3 = int(2000 * share)
    for pt in (0.95, 0.945, 0.94, 0.935):
        xs = np.arange(nd3 + 1); w = binom.pmf(xs, nd3, pt)
        with np.errstate(invalid="ignore"):
            post = beta.pdf(pg[None, :], xs[:, None] + 0.5, nd3 - xs[:, None] + 0.5)
            post = np.nan_to_num(post / post.sum(1, keepdims=True))
        pred = {n: post @ c for n, c in curves.items()}
        need = np.full(len(xs), np.inf)
        for n in sorted(curves, reverse=True):
            need[pred[n] >= 0.95] = n
        fire = w[np.isinf(need)].sum()
        ok = ~np.isinf(need)
        en = (w[ok] * need[ok]).sum() / w[ok].sum() if ok.any() else float("nan")
        pr = {n: (w * (pred[n] >= .95)).sum() for n in (2000, 4000, 8000)}
        print(f"  D3 share {share} (D3 boundary n {nd3}), true {pt}: predictive >= 0.95 reached at supported 2000/4000/8000 "
              f"with {pr[2000]:.3f}/{pr[4000]:.3f}/{pr[8000]:.3f}; fallback fires {fire:.3f}; "
              f"E[supported n | no fire] {en:.0f}; true pass at cap {pass_curve(8000, pt):.3f}")
for F in REGULAR:
    rows = [(fam, s, s2) for fam, s, s2 in BOUND[F]]
    rows = rows[:1] + rows                    # the ladder boundary runs with and without id
    base = sum(4000 for _ in rows)
    cap = sum(r400(8000, s) for _, s, _ in rows)
    nxt = sum(r400(8000, s2) for _, _, s2 in rows)
    print(f"  F={F}: four boundary rows: fits at R = 4000 {base}; at 8000 supported {cap} "
          f"(+{(cap - base) * 0.57 / 3600:.1f} CPU-h over R = 4000); all four moved to the next cell up, at 8000 supported, "
          f"+{nxt * 0.57 / 3600:.1f} CPU-h")

print("\nC2. Control 4 power (bar: CP99 lower >= 0.92 fails), on the mutation-supported replicates")
for n in (1900, 2000):
    print(f"  n={n}: P(fail) at 0.89 {1 - pass_curve(n, .89):.4f}, 0.90 {1 - pass_curve(n, .90):.4f}, 0.91 {1 - pass_curve(n, .91):.4f},"
          f" 0.92 {1 - pass_curve(n, .92):.4f}, 0.93 {1 - pass_curve(n, .93):.4f}, 0.94 {1 - pass_curve(n, .94):.4f}")

print("\nC3. SuperLearner detector on supported replicates (kappa_SL >= F_C1), R = 600")
for rel in (0.06, 0.08, 0.10):
    sh = norm.cdf(np.log(1.1) / rel)
    print(f"  log-count sd {rel}: share supported at median 1.1F {sh:.3f}, n about {600 * sh:.0f}")


def cp_hi(x, n, a=0.005):
    return np.where(x < n, beta.ppf(1 - a, x + 1, np.maximum(n - x, 1e-9)), 1.0)


for n in (510, 540, 580):
    xs = np.arange(n + 1); flag = cp_hi(xs, n) < 0.95
    pf = {p: binom.pmf(xs, n, p)[flag].sum() for p in (0.95, 0.94, 0.93, 0.92, 0.90)}
    sd = 0.75 / np.sqrt(n)
    ps = {r0: norm.cdf((0.96 - 2.576 * sd - r0) / sd) for r0 in (1.0, 0.92, 0.90, 0.88)}
    fam_ind = 1 - (1 - pf[0.95]) ** 2 * (1 - ps[1.0]) ** 2
    print(f"  n={n}: coverage flag at 0.95/0.94/0.93/0.92/0.90 " + "/".join(f"{pf[p]:.4f}" for p in pf)
          + f"; SE flag at 1.00/0.92/0.90/0.88 " + "/".join(f"{ps[r]:.4f}" for r in ps)
          + f"; family false flag (4 tests at 0.95, 1.00) independent {fam_ind:.4f}, union bound {2 * pf[0.95] + 2 * ps[1.0]:.4f}")
gen = np.random.default_rng(3)
for df in (np.inf, 7.5, 5.0):
    flags = 0
    for _ in range(4000):
        ps_ = draw_psi(gen, 540, df); ss = 1 + 0.15 * gen.standard_normal(540)
        r = ss.mean() / ps_.std(ddof=1)
        IF = r * ((ss - ss.mean()) / ss.mean() - ((ps_ - ps_.mean()) ** 2 - ps_.var(ddof=1)) / (2 * ps_.var(ddof=1)))
        flags += (r + 2.576 * IF.std(ddof=1) / np.sqrt(540)) < 0.96
    print(f"  bootstrap-SE SE-ratio flag at true 1.00, n=540, psi {df}: {flags / 4000:.4f}")

print("\nC4. Influence-function SE against a real bootstrap (B = 2000) of r on simulated bins")
gen = np.random.default_rng(4)
for df in (np.inf, 7.5, 5.0):
    for n in (200, 1000):
        rat = []
        for _ in range(40):
            ps_ = draw_psi(gen, n, df); ss = 1 + 0.15 * gen.standard_normal(n)
            r = ss.mean() / ps_.std(ddof=1)
            IF = r * ((ss - ss.mean()) / ss.mean() - ((ps_ - ps_.mean()) ** 2 - ps_.var(ddof=1)) / (2 * ps_.var(ddof=1)))
            i = gen.integers(0, n, (2000, n))
            bs = ss[i].mean(1) / ps_[i].std(1, ddof=1)
            rat.append((IF.std(ddof=1) / np.sqrt(n)) / bs.std())
        print(f"  psi {df}, n={n}: IF SE / bootstrap SE, mean {np.mean(rat):.3f} (min {np.min(rat):.3f}, max {np.max(rat):.3f})")
