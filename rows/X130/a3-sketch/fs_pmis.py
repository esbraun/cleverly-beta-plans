import os
import sys, json, numpy as np, warnings
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ext
from ext import *
warnings.simplefilter("ignore")
law = sys.argv[1]; binary = law == "L2"
rows = {json.loads(l)["sample"]: json.loads(l) for l in open(f"run_{law}_P-mis.jsonl")}
out = []
for s in range(501, 513):
    real = L.draw_law(law, 1000, s, slope=SLOPE)
    props, best = crossfit(real, s); e = props["selected"][0]
    p0, p1 = reference(real, e, s, binary); m = unit_means(real, p0, p1, binary)
    X = real[COLS].to_numpy(float); n = len(e)
    XX = np.vstack([X, X]); yy = np.r_[np.ones(n), np.zeros(n)]; ww = np.r_[e, 1 - e]
    g = np.clip(LogisticRegression(max_iter=5000, C=1e6).fit(XX, yy, sample_weight=ww).predict_proba(X)[:, 1], .023, .977)
    D = np.vstack([np.column_stack([np.ones(n), X]), np.column_stack([np.zeros(n), X])])
    t = np.r_[m[:, 1], m[:, 0]]
    if binary:
        Dt = np.vstack([D, D]); yt = np.r_[np.ones(2*n), np.zeros(2*n)]; wt = np.r_[ww*t, ww*(1-t)]
        Q = LogisticRegression(max_iter=5000).fit(Dt, yt, sample_weight=wt).predict_proba(D)[:, 1]
    else:
        Q = LinearRegression().fit(D, t, sample_weight=ww).predict(D)
    b = (e - g) * ((m[:, 1] - Q[:n]) / g + (m[:, 0] - Q[n:]) / (1 - g))
    taub = m[:, 1] - m[:, 0]
    U = np.sum((taub - taub.mean() + b - b.mean()) ** 2) / n**2
    d = rows[s]; sd = d["sd"]
    reading = d["bias"][0]; hw = 1.96 * np.sqrt(sd**2/400 + U) / sd
    out.append((s, round(reading, 2), round(float(b.mean())/sd, 2), round(float(np.sqrt(U))/sd, 3), round(hw, 2), reading - hw > 0.2))
    print(out[-1], flush=True)
print(law, "confident with U_n widening:", sum(o[-1] for o in out), "of", len(out))
