"""P(max of k 20,000 gaps <= bound) under a lognormal fitted to the pilot gaps (mode pc), and the
2,000-median clause likewise; complements the bootstrap, which cannot exceed the sample maximum."""
import json, numpy as np
from scipy.stats import norm
rows = [json.loads(l) for l in open("/tmp/claude-0/fix9-plan/ictm_poly.jsonl")]
B = {"G": (0.10, 0.10), "T": (0.05, 0.03), "C": (0.10, 0.10), "S": (0.05, 0.05)}
for L, (b2, b20) in B.items():
    g20 = np.log([r["gap"] for r in rows if r["law"] == L and r["n"] == 20000 and r["mode"] == "pc"])
    g2 = np.log([r["gap"] for r in rows if r["law"] == L and r["n"] == 2000 and r["mode"] == "pc"])
    mu, sd = g20.mean(), g20.std(ddof=1)
    p1 = norm.cdf((np.log(b20) - mu) / sd)
    print(json.dumps(dict(law=L, mu20=round(float(np.exp(mu)), 4), sdlog20=round(float(sd), 3), p_max30=round(float(p1 ** 30), 4),
                          p_max10=round(float(p1 ** 10), 4), sdlog2=round(float(g2.std(ddof=1)), 3))))
