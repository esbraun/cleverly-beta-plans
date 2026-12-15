"""usage: wrong_read800.py ROOT DIR : the Rev 8 wrong-outcome pilot at 800 draws per link (new fit only): bias, remainder, controls."""
import json, sys
import numpy as np
root, d = sys.argv[1], sys.argv[2]
sys.path.insert(0, root); sys.path.insert(0, root + "/src")
from tests.studies import repeated_sizing as rs
from tests.studies import stratified_alternating_law as law
from tests.studies.canonical_stratified_incremental_msm import STUDY
m = STUDY.margins
for link in ["identity", "logit"]:
    T = law.l2_truths(link)
    N = [json.loads(x) for x in open(f"{d}/w-new-{link}.jsonl")]
    print(link, len(N), "conv", sum(x["conv"] for x in N), "distinct r", len({x["r"] for x in N}))
    print(f"{'name':24s} bias/sd  mcse  rem/sd  sd/se  ctl/ctlsd  ctl/sd  ctl_fail@1200 @1600 @2000")
    for k in T:
        if not k.startswith("msm["): continue
        n = np.array([x[k] for x in N]); t = T[k]
        sd = n[:, 0].std(ddof=1); csd = n[:, 3].std(ddof=1)
        cb = (n[:, 3].mean() - t) / csd
        fails = [1 - rs.bias_equivalent_probability(m, cb, R) for R in (1200, 1600, 2000)]
        print(f"{k:24s} {(n[:,0].mean()-t)/sd:+.3f} {1/np.sqrt(len(N)):.3f} {n[:,2].mean()/sd:+.3f} {sd/n[:,1].mean():.3f} "
              f"{cb:+7.2f} {(n[:,3].mean()-t)/sd:+6.2f}  " + " ".join(f"{f:.4f}" for f in fails))
