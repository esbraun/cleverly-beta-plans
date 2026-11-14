"""Review 3, finding 2: pass probabilities of the declared tail readings (plan 5.1), from the probe
counts, as the design test computes them.  For a clause "at most c of m draws exceed t", the probe's
k of M draws above t give a Jeffreys posterior Beta(k + 1/2, M - k + 1/2) on the exceedance rate, and
the clause's predictive pass probability is the beta-binomial P(X <= c) for m draws.  The plug-in
value at the point estimate k/M is printed beside it (binomial), and the family product over cells."""
import json, collections
import numpy as np
from scipy import stats
P = "/tmp/claude-0/fix9-plan/"


def pred(k, M, m, c):
    return float(stats.betabinom.cdf(c, m, k + 0.5, M - k + 0.5))


def plug(k, M, m, c):
    return float(stats.binom.cdf(c, m, k / M)) if M else float("nan")


cells = []
# boosting, 2,000, rev 3 reading on the rev 3 grid (reread3: G, T, C, S; lrnbB / lrnb: B, U with support)
v = collections.defaultdict(list)
for line in open(P + "reread3.jsonl"):
    r = json.loads(line)
    if r["learner"] == "hgb" and r["grid"] == "v4" and r["n"] == 2000:
        v[r["law"]].append(r["nearest"])
for line in open(P + "lrnb.jsonl"):
    r = json.loads(line)
    if r["learner"] == "hgb":
        v[r["law"]].append(r["v4|r3sup"])
v20 = collections.defaultdict(list)
for f in ("hgb20k.jsonl", "hgb20k_b.jsonl", "hgb20k_c.jsonl", "hgb20k_s.jsonl"):
    try:
        for line in open(P + f):
            r = json.loads(line)
            v20[r["law"]].append(r["v4|r3"])
    except FileNotFoundError:
        pass
out = {}
fam_pred = fam_plug = 1.0
for law in "GTCSBU":
    x = np.array(v[law])
    for t, c, m in ((1.0, 2, 20), (3.0, 0, 20)):
        k = int((x > t).sum())
        pp, pl = pred(k, x.size, m, c), plug(k, x.size, m, c)
        out[f"boost2k_{law}_>{t}"] = dict(k=k, M=int(x.size), pred=round(pp, 3), plugin=round(pl, 3))
        fam_pred *= pp; fam_plug *= pl
for law in "GTCS":
    x = np.array(v20[law])
    if x.size:
        k = int((x > 0.5).sum())
        pp = pred(k, x.size, 10, 1)
        out[f"boost20k_{law}_>0.5"] = dict(k=k, M=int(x.size), pred=round(pp, 3), values=[round(float(i), 3) for i in x])
        fam_pred *= pp
out["family_pred"] = round(fam_pred, 3)
out["family_plugin_2k"] = round(fam_plug, 3)
# review 3.1, finding 10: the count ceiling, the 0.95 predictive quantile of the number of 2,000
# draws above 1.0 out of 20, from the Jeffreys posterior of each law's probe count
for law in "GTCSBU":
    r = out[f"boost2k_{law}_>1.0"]
    d = stats.betabinom(20, r["k"] + 0.5, r["M"] - r["k"] + 0.5)
    out[f"ceiling_{law}_of20"] = int(d.ppf(0.95))
out["binom_at_p0.10_2of20"] = round(float(stats.binom.cdf(2, 20, 0.10)), 3)
print(json.dumps(out, indent=1))
