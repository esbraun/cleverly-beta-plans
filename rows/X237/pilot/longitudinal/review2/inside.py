"""Designs inside both limits (d/m <= .02 and d/(4E) <= .02) with a strongly predictive history. Library fits, narrow control.
Usage: inside.py OUT REPS FILTER"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import law, events
CELLS = [dict(name=f"in-K{K}-n{n}-b{b}-sd{s}-d{p}", K=K, n=n, p=p, b0=b, sd=s) for K, n, b, s, ps in (
    (2, 2000, -.8, 4., (2, 9)), (2, 2000, -.8, 2.5, (2, 9)), (3, 4000, -1., 4., (2, 9))) for p in ps]
if __name__ == "__main__":
    law.one = events.one
    pick = [c for c in CELLS if sys.argv[3] in c["name"]]
    for c in pick:
        t = min(min(q, 1 - q) for q in (events.truth(c, 0), events.truth(c, c["K"])))
        m = c["n"] / 2 ** c["K"]
        print(f"{c['name']}: m={m:.0f} E={m*t:.0f} d/m={c['p']/m:.4f} d/(4E)={c['p']/(4*m*t):.4f}", flush=True)
    law.run(pick, int(sys.argv[2]), sys.argv[1], workers=2)
