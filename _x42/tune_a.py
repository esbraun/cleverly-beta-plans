"""X42a law tuning: fatigue counts discounts sent to engaged customers."""
import itertools, sys
import numpy as np
from scipy.special import expit

PLANS = {
 "none": lambda l: "none", "discount": lambda l: "discount", "shipping": lambda l: "shipping",
 "win_back": lambda l: "discount" if l == 0 else "none",
 "win_back_ship": lambda l: "discount" if l == 0 else "shipping"}

def truth(rule, c, nodes=48):
    x, w = np.polynomial.hermite_e.hermegauss(nodes); w = w / w.sum(); tot = 0.0
    for ten, wt in zip(x, w):
        for path in itertools.product((0, 1), repeat=4):
            pr = expit(c["l1_0"] + c["l1_t"] * ten) if path[0] else 1 - expit(c["l1_0"] + c["l1_t"] * ten)
            d = 0
            for t in range(3):
                a = rule(path[t])
                d += (a == "discount") and path[t] == 1
                q = expit(c["n0"] + c["nl"] * path[t] + c["nd"] * (a == "discount") + c["ns"] * (a == "shipping") + c["nt"] * ten)
                pr *= q if path[t + 1] else 1 - q
            y = expit(c["y0"] + c["yl"] * path[3] + c["yt"] * ten - c["fat"] * d + c["yi"] * path[3] * ten)
            tot += wt * pr * y
    return tot

base = dict(l1_0=0.2, l1_t=0.5, n0=-0.4, nl=1.2, nd=0.9, ns=0.5, nt=0.3, y0=-0.6, yl=0.9, yt=0.4, fat=0.35, yi=0.5)
if __name__ == "__main__":
    import json
    for over in [{}, {"nd": 1.4, "fat": 0.5, "yl": 1.2}, {"nd": 1.6, "fat": 0.6, "yl": 1.3, "ns": 0.6}, {"nd": 1.5, "fat": 0.8, "yl": 1.4, "ns": 0.5}]:
        c = {**base, **over}
        tr = {k: truth(f, c) for k, f in PLANS.items()}
        print(over, {k: round(v, 4) for k, v in tr.items()}, "wb-none %.3f wb-disc %.3f" % (tr["win_back"] - tr["none"], tr["win_back"] - tr["discount"]))
