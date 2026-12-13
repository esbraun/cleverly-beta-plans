"""usage: wrong_read.py ROOT DIR : paired reading of the Rev 7 wrong-outcome pilot, old (66c91ff627) vs new (Rev 8)."""
import json, sys
import numpy as np
root, d = sys.argv[1], sys.argv[2]
sys.path.insert(0, root); sys.path.insert(0, root + "/src")
from tests.studies import stratified_alternating_law as law
for link in ["identity", "logit"]:
    T = law.l2_truths(link)
    N = {x["r"]: x for x in map(json.loads, open(f"{d}/w-new-{link}.jsonl"))}
    O = {x["r"]: x for x in map(json.loads, open(f"{d}/w-old-{link}.jsonl"))}
    rs = sorted(set(N) & set(O))
    print(link, len(rs), "conv", sum(N[r]["conv"] for r in rs), sum(O[r]["conv"] for r in rs))
    print(f"{'name':24s} maxd/SE  bN/sdN  mcse  bO/sdO remN/sd sdN/sdO seN/seO sd/seN sd/seO ctlN/sdN ctlΔ")
    for k in T:
        if not k.startswith("msm["): continue
        n = np.array([N[r][k] for r in rs]); o = np.array([O[r][k] for r in rs]); t = T[k]
        sdn, sdo = n[:, 0].std(ddof=1), o[:, 0].std(ddof=1)
        d_ = np.abs(n[:, 0] - o[:, 0]) / o[:, 1]
        ctl = (n[:, 3].mean() - t) / sdn
        print(f"{k:24s} {d_.max():.3f} {(n[:,0].mean()-t)/sdn:+.3f} {1/np.sqrt(len(rs)):.3f} {(o[:,0].mean()-t)/sdo:+.3f} "
              f"{np.mean(n[:,2])/sdn:+.3f} {sdn/sdo:.3f} {np.mean(n[:,1]/o[:,1]):.3f} {sdn/n[:,1].mean():.3f} {sdo/o[:,1].mean():.3f} "
              f"{ctl:+.2f} {np.abs(n[:,3]-o[:,3]).max():.1e}")
