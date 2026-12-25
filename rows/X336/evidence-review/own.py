"""Coverage of V and its reference by the number of thin sampling units, design by design.

usage: own.py kind draws ; V is 1 in K of 40 sampling units, true slope .4
"""
import sys
from common import *  # noqa
kind, draws = sys.argv[1], int(sys.argv[2])
for K in (3, 4, 6, 9, 40):
    hit = {"V": [], "(intercept)": []}; se, est, df, held = [], [], [], 0
    for seed in range(draws):
        if K == 40:
            fr = units(tuple(range(0, 40, 2)), seed=seed)
        else:
            fr = units(tuple(np.random.default_rng(seed).permutation(40)[:K].tolist()), seed=seed)
        r = point(*design(fr, kind), terms=("V",))
        e = named(r, "V")
        if not e.supplies_inference: held += 1; continue
        # Y's effect of V is .4 and X, W are independent of it
        hit["V"].append(e.ci[0] <= 0.4 <= e.ci[1]); se.append(e.std_error); est.append(e.psi); df.append(e.reference_df)
        i = named(r, "(intercept)"); hit["(intercept)"].append(i.supplies_inference and i.ci[0] <= 0.5 <= i.ci[1])
    print(f"{kind} K={K:2d}: shown {len(se)}/{draws} cover V {np.mean(hit['V']):.3f} int {np.mean(hit['(intercept)']):.3f} SE/SD {np.sqrt(np.mean(np.square(se)))/np.std(est):.3f} median SE {np.median(se):.4f} df {np.median(df):.1f}", flush=True)
