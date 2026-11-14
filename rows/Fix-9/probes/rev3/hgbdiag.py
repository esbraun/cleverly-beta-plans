"""Major 3: diagnose the booster's bad draws on the refined grid from cached fits.
argv: law n.  Per draw and grid: ratio error under histogram / rev 2 / rev 3 readings and with the
exact masses on the same grid; for the worst rows, the bin of a and of a - delta, rows in the bin,
log(p_hat/p_exact) there, and the share of squared error from the outermost bins."""
import glob, json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, recon, rread
TR = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))
law, n = sys.argv[1], int(sys.argv[2])
psi0, bound = TR[law]
for f in sorted(glob.glob(f"/tmp/claude-0/fix9-plan/cache/hgb_{law}_{n}_*_*.npz"),
                key=lambda s: (int(s.split("_")[-2]), s)):
    z = np.load(f); p, e, a, w1, w2 = z["p"], z["e"], z["a"], z["w1"], z["w2"]
    d, g = int(f.split("_")[-2]), f.split("_")[-1][:-4]
    c = laws.c_of(w1, w2); rt = laws.r0(law, a, w1, w2)
    occ = np.histogram(a, e)[0] > 0
    counts = np.histogram(a, e)[0]
    pe = laws.bin_probs(law, e, c)
    row = dict(law=law, n=n, draw=d, grid=g, B=int(e.size - 1))
    R = {"step": lambda q, v: recon.step(q, e, v), "cpoly": lambda q, v: recon.cpoly(q, e, v, occ),
         "r3": lambda q, v: rread.rpoly(q, e, v, occ), "r3mm": lambda q, v: rread.rpoly(q, e, v, occ, slope_rule="minmod"),
         "unc": lambda q, v: rread.rpoly(q, e, v, occ, iters=0)}
    for name, fn in R.items():
        rn = laws.ratio_from(law, lambda v: fn(p, v), a)
        err2 = (rn - rt) ** 2
        row[name] = round(float(np.sqrt(err2.mean()) / bound), 4)
        if name in ("step", "r3"):
            row["exact_" + name] = round(float(np.sqrt(np.mean((laws.ratio_from(law, lambda v: fn(pe, v), a) - rt) ** 2)) / bound), 4)
        if name == "r3":
            B = e.size - 1
            ib = np.clip(np.searchsorted(e, a, side="right") - 1, 0, B - 1)
            top = np.argsort(err2)[::-1][:5]
            row["top_share"] = round(float(err2[top].sum() / err2.sum()), 3)
            row["worst"] = [dict(a=round(float(a[i]), 2), bin=int(ib[i]), of=B, rows=int(counts[ib[i]]),
                                 r0=round(float(rt[i]), 2), rn=round(float(rn[i]), 2),
                                 lp_a=round(float(np.log(p[i, ib[i]] / pe[i, ib[i]])), 2),
                                 lp_prev=round(float(np.log(p[i, max(ib[i] - 1, 0)] / pe[i, max(ib[i] - 1, 0)])), 2),
                                 lp_next=round(float(np.log(p[i, min(ib[i] + 1, B - 1)] / pe[i, min(ib[i] + 1, B - 1)])), 2))
                            for i in top[:3]]
    # how wrong is the fitted p in the outer bins (rows' own mass-weighted), vs the core
    lr = np.log(np.clip(p, 1e-300, None) / np.clip(pe, 1e-300, None))
    outer = (np.arange(e.size - 1) < 3) | (np.arange(e.size - 1) >= e.size - 4)
    wgt = pe
    row["outer_abslog"] = round(float(np.sum(wgt[:, outer] * np.abs(lr[:, outer])) / np.sum(wgt[:, outer])), 3)
    row["core_abslog"] = round(float(np.sum(wgt[:, ~outer] * np.abs(lr[:, ~outer])) / np.sum(wgt[:, ~outer])), 3)
    print(json.dumps(row), flush=True)
