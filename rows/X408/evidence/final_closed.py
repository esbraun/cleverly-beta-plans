"""Part A of limits.md: pilot.py's cells on fresh draws. final_closed.py <n> <seed> <samples per cell>"""
import sys, numpy as np, pilot
n, seed, R = map(int, sys.argv[1:]); keys = ["T2", "P2", "P2-Q2", "T2-T1", "d:P2", "d:T2-T1", "|", "rmst3", "d:T2", "d:rmst3", "1,.9"]
print(f"{'n':>5} {'h1':>4} {'share':>5} {'d*m':>4} P(full) " + " ".join(f"{k:>7}" for k in keys))
for h1 in (.2, .7):
    for share in (.5, .1):
        for dm in (1, 3):
            d = dm / (n / 2 * (1 - h1)); g = np.random.default_rng([seed, n, int(10 * h1), int(10 * share), dm]); got = []; tried = 0
            while len(got) < R:
                tried += 1; o = pilot.one(g, n, h1, d, share)
                if o: got.append(o)
            print(f"{n:5} {h1:4} {share:5} {dm:4} {len(got)/tried:7.3f} " + " ".join(f"{'|':>7}" if k == "|" else f"{np.mean([o[k][0] for o in got]):7.3f}" for k in keys), flush=True)
