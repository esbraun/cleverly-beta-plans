import pandas as pd, numpy as np, glob, sys
from scipy import stats
D = sys.argv[1]
d = pd.concat([pd.read_csv(f) for f in glob.glob(sys.argv[2] if len(sys.argv) > 2 else f"{D}/pilot_*.csv")])
lost = d[d.est=="lost"].groupby(["kind","J"]).size()
d = d[d.est!="lost"]
rng = np.random.default_rng(0)
out = []
for (kind, est, J), g in d.groupby(["kind","est","J"]):
    sd = g.psi.std(); se = g.se.mean(); n = len(g)
    # bootstrap 99% CI for SE ratio and paired iid/cluster ratio
    b = rng.integers(0, n, size=(2000, n))
    psi, s, i = g.psi.to_numpy(), g.se.to_numpy(), g.iid.to_numpy()
    ser = s[b].mean(1)/psi[b].std(1, ddof=1)
    pr = i[b].mean(1)/s[b].mean(1)
    out.append(dict(kind=kind, est=est, J=J, n=n, cov=g.cover.mean(), se_ratio=se/sd,
        se_lo=np.quantile(ser,.005), se_hi=np.quantile(ser,.995), paired=i.mean()/s.mean(),
        paired_hi=np.quantile(pr,.995), std_bias=(g.psi-g.truth).mean()/sd, shown=g.shown.mean()))
r = pd.DataFrame(out)
print(r.round(3).to_string(index=False)); print("lost", lost.to_dict())
