"""Summarise the rev B3 pre-study, pooled with review B2's Super Learner data sets (seeds 301-310)."""
import glob, json, subprocess, sys
import numpy as np
from scipy.stats import beta
def cp(x, n): return (beta.ppf(.025, x, n-x+1) if x else 0., beta.ppf(.975, x+1, n-x) if x < n else 1.)
rows = [json.loads(l) for f in sorted(glob.glob("*.jsonl")) for l in open(f)]
rev = [json.loads(l) for f in sorted(glob.glob("../review2/sl_*.jsonl")) for l in open(f)]
pil = [json.loads(l) for l in open("../ladder_results.jsonl")]
def line(tag, v):
    rho = np.array([x["rho"] for x in v]); p = np.array([x["pvalue"] for x in v])
    up = int(((p < .05) & (rho > 1)).sum()); lo = int(((p < .05) & (rho < 1)).sum()); n = len(v)
    a, b = cp(up, n); psi = np.array([x["psi"] for x in v]); se = np.array([x["se"] for x in v])
    print(f"| {tag} | {n} | {up} ({a:.2f} to {b:.2f}) | {lo} | {np.median(rho):.3f} | {np.log(rho).mean():+.3f} ({np.log(rho).std(ddof=1):.3f}) | {se.mean()/psi.std(ddof=1):.2f} | {np.mean([x['secs'] for x in v]):.0f} |")
    return up, n
print("| pipeline | data sets | rho>1 rejections (CP 95%) | rho<1 | median rho | mean log rho (SD) | mean SE / SD psi | s per data set |")
ok = [x for x in rows if x["pipeline"] == "oksl"]; okc = [x for x in rows if x["pipeline"] == "oksl-C"]
insc_all = [x for x in rows if x["pipeline"] == "ins-C"]
insc = [x for x in insc_all if 140 <= x["seed"] <= 159]
insc_new = [x for x in insc_all if 500 <= x["seed"] <= 539]
line("Q-ok SL, pre-study (400-439)", ok); line("Q-ok SL, review B2 (301-310)", rev)
u1, n1 = line("Q-ok SL, pooled", ok + rev)
u2, n2 = line("Q-ok-C SL, pre-study (400-439)", okc)
line("Q-ins-C, extra (140-159)", insc)
line("Q-ins-C, review B3 (500-539)", insc_new)
u3, n3 = line("Q-ins-C, pooled with pilot", insc_all + [x for x in pil if x["pipeline"] == "ins-C"])
print("CPU-min (pre-study):", round(sum(x["secs"] for x in rows)/60, 1))
for args in ((33, 60, u1, n1), (u3, n3, u2, n2)):
    subprocess.run([sys.executable, "passprob.py", *map(str, args)])
