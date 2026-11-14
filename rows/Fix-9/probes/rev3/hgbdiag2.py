"""Review 3, finding 2: the signature of the booster's known misfit, per cached fit.
argv: law n [prefix]  (law in G, T, C, S read from cache/hgb_*; law B from cache/b_hgb_*, read with
the declared support [0, u(W)] and plan p2).

Per draw and grid, under the rev 3 reading (own-secant end bins): the ratio error of the fitted bin
probabilities and of the exact bin probabilities on the same grid; the share of the squared error in
the five worst rows (top5); and, at each of those rows, log(p_hat / p_exact) in the bin of A and of
A - delta (the bins the ratio reads), the bin's row count, and whether the bin is one of the three
outermost bins on its side.  Signature (declared in plan 5.1): exact-mass error <= 0.15, top5 >= 0.5,
and at the worst row the fitted log probability of the denominator bin (the bin of A) is at least 2
below the exact one, or that of the numerator bin at least 2 above it."""
import glob, json, sys
import numpy as np
sys.path.insert(0, "/tmp/claude-0/fix9-plan")
import laws, lawsb, rread
law, n = sys.argv[1], int(sys.argv[2])
if law == "B":
    psi0, bound = json.load(open("/tmp/claude-0/fix9-plan/truthb.json"))["B"]
    files = glob.glob(f"/tmp/claude-0/fix9-plan/cache/b_hgb_B_{n}_*_*.npz")
else:
    psi0, bound = json.load(open("/tmp/claude-0/fix9-plan/truth2.json"))[law]
    files = glob.glob(f"/tmp/claude-0/fix9-plan/cache/hgb_{law}_{n}_*_*.npz")
DELTA = 1.0
for f in sorted(files, key=lambda s: (s.split("_")[-1], int(s.split("_")[-2]))):
    z = np.load(f); p, e, a, w1, w2 = z["p"], z["e"], z["a"], z["w1"], z["w2"]
    d, g = int(f.split("_")[-2]), f.split("_")[-1][:-4]
    occ = np.histogram(a, e)[0] > 0
    counts = np.histogram(a, e)[0]
    B = e.size - 1
    if law == "B":
        u = lawsb.upper("B", w1, w2); lo = np.zeros(a.size)
        pe = lawsb.bin_probs("B", e, w1, w2)
        rt = lawsb.r0("B", a, w1, w2)
        read = lambda q, v: rread.rpoly(q, e, v, occ, lo, u)
        ratio = lambda q: lawsb.ratio_from("B", lambda v: read(q, v), a, w1, w2)
    else:
        c = laws.c_of(w1, w2)
        pe = laws.bin_probs(law, e, c)
        rt = laws.r0(law, a, w1, w2)
        read = lambda q, v: rread.rpoly(q, e, v, occ)
        ratio = lambda q: laws.ratio_from(law, lambda v: read(q, v), a)
    rn = ratio(p)
    err2 = (rn - rt) ** 2
    row = dict(law=law, n=n, draw=d, grid=g, B=int(B),
               r3=round(float(np.sqrt(err2.mean()) / bound), 4),
               exact_r3=round(float(np.sqrt(np.mean((ratio(pe) - rt) ** 2)) / bound), 4))
    top = np.argsort(err2)[::-1][:5]
    row["top5"] = round(float(err2[top].sum() / err2.sum()), 3)
    ib = np.clip(np.searchsorted(e, a, side="right") - 1, 0, B - 1)
    ip = np.clip(np.searchsorted(e, a - DELTA, side="right") - 1, 0, B - 1)
    lr = np.log(np.clip(p, 1e-300, None) / np.clip(pe, 1e-300, None))
    worst = []
    for i in top:
        worst.append(dict(a=round(float(a[i]), 2), r0=round(float(rt[i]), 2), rn=round(float(rn[i]), 2),
                          bin=int(ib[i]), rows=int(counts[ib[i]]),
                          outer=bool(ib[i] < 3 or ib[i] >= B - 3),
                          lp_den=round(float(lr[i, ib[i]]), 2), lp_num=round(float(lr[i, ip[i]]), 2)))
    row["worst"] = worst
    w0 = worst[0]
    row["signature"] = bool(row["exact_r3"] <= 0.15 and row["top5"] >= 0.5
                            and (w0["lp_den"] <= -2 or w0["lp_num"] >= 2))
    print(json.dumps(row), flush=True)
