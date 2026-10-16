import sys, numpy as np
from cleverly.datasets import make_sequential_offers, OFFER_PLANS
n = int(sys.argv[1]); seeds = [int(s) for s in sys.argv[2].split(",")]
for seed in seeds:
    panel, _ = make_sequential_offers(n, seed=seed)
    w = panel.pivot(index="customer", columns="week")
    out = []
    for k, f in OFFER_PLANS.items():
        ok = np.ones(len(w), bool)
        for t in (1, 2, 3):
            e = w[("engaged", t)].to_numpy()
            seen = w[("offer", t)].notna().to_numpy()
            want = np.asarray(f(np.nan_to_num(e).astype(int)), dtype=object)
            ok &= seen & (w[("offer", t)].to_numpy() == want) & (w[("consent", t)].to_numpy() == 1)
        out.append(f"{k} {ok.sum()} ({ok.mean():.3%})")
    print(seed, "followers:", " | ".join(out), "| censored by week 3: %.3f" % (1 - w[("consent", 3)].eq(1).mean()))
print("min cumulative logged product, any plan: 0.25**3 =", 0.25**3)
