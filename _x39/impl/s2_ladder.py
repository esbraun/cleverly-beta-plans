import json, glob, re, warnings; warnings.simplefilter("ignore")
import pandas as pd, numpy as np
import tests.long_horizon_pilots as P
root = P.default_scratch() / "x39-pilots" / P.key()
f = P._read_sample(root, "truth_boot")
f = f[f["stream"].str.contains("|S2:", regex=False)]
ident = next(s for s in f["stream"].unique() if "S2:categorical_k5|" in s)
rows = []
for path in glob.glob("/home/claude/x39-bt/derived_S2_categorical_k5/*.json"):
    r = int(re.findall(r"(\d+)\.json", path)[0])
    for est, (lo, hi, truth, psi, se) in json.load(open(path)).items():
        rows.append(dict(stream=ident, replicate=r, estimand=est, truth=truth, estimate=psi, std_error=se,
                         ci_lower=lo, ci_upper=hi, covered=int(lo <= truth <= hi), interval="", n_failed=0,
                         sparse_warning=0, failure=""))
extra = pd.DataFrame(rows)
both = pd.concat([f, extra], ignore_index=True)
k5 = both[both.stream == ident]
print("categorical_k5 replicates:", k5.replicate.nunique())
for e, g in k5.groupby("estimand"):
    print(f"  {e:40s} cov {g.covered.mean():.4f} (pilot 400: {g[g.replicate<400].covered.mean():.4f}, fresh 800: {g[g.replicate>=400].covered.mean():.4f})")
print("\n".join(l for l in P.read_truth_boot(both) if l.startswith("S2")))
