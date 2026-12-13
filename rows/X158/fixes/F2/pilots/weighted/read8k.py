import json, sys, numpy as np
sys.path.insert(0, "/home/user/cleverly-tmle")
from tests.studies import stratified_alternating_law as law
for link in ("identity", "logit"):
    new = {r["r"]: r for r in map(json.loads, open(f"/tmp/x158pilot/n8k-new-{link}.jsonl"))}
    old = {r["r"]: r for r in map(json.loads, open(f"/tmp/x158pilot/n8k-old-{link}.jsonl"))}
    common = sorted(set(new) & set(old)); truth = law.l2_truths(link)
    print(link, "R =", len(common), "conv new", sum(new[r]["conv"] for r in common))
    for name in [k for k in truth if k.startswith("msm[")]:
        pn = np.array([new[r][name] for r in common]); po = np.array([old[r][name] for r in common])
        d = (pn[:, 0] - po[:, 0]) / po[:, 1]
        cov = lambda p: np.mean(np.abs(p[:, 0] - truth[name]) <= 1.959964 * p[:, 1])
        print(f"  {name:24s} diff/SE mean {d.mean():+.4f} max|.| {np.abs(d).max():.4f} | SE new/old {np.mean(pn[:,1]/po[:,1]):.5f} | sd/se new {pn[:,0].std(ddof=1)/pn[:,1].mean():.3f} old {po[:,0].std(ddof=1)/po[:,1].mean():.3f} | cov new {cov(pn):.3f} old {cov(po):.3f}")
