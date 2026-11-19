"""Check regen's committed coverage against main's logit interval audit (interval-audit.parquet)."""
import sys
import pandas as pd
audit = pd.read_parquet(sys.argv[1]); regen = pd.read_parquet(sys.argv[2]); main = pd.read_parquet(sys.argv[3])
perf = audit[audit.source != "property"]
k = ["implementation", "scenario", "estimand", "replicate"]
j = perf[k + ["covered_shipped"]].merge(regen[k + ["covered"]], on=k).merge(
    main[k + ["covered"]].rename(columns={"covered": "covered_main"}), on=k)
print("performance replicates in audit:", len(perf), "matched:", len(j))
print("regen covered == audit covered_shipped:", int((j.covered.astype(int) == j.covered_shipped).sum()), "of", len(j))
g = j.groupby(["scenario", "estimand"]).agg(main=("covered_main", "mean"), audit=("covered_shipped", "mean"), regen=("covered", "mean"))
print(g.to_string())
# groups not in the audit: did coverage change?
other = regen.merge(main, on=k, suffixes=("", "_m"))
other = other[other.implementation == "cleverly-mtp-pricing"]
keys = set(map(tuple, perf[["scenario", "estimand"]].drop_duplicates().values))
o = other[[ (s, e) not in keys for s, e in zip(other.scenario, other.estimand)]]
print("cleverly groups outside the audit with any coverage flip:", int((o.covered != o.covered_m).sum()))
print(o.groupby(["scenario", "estimand"]).agg(main=("covered_m", "mean"), regen=("covered", "mean"),
      flips=("covered", lambda s: int((s != o.loc[s.index, "covered_m"]).sum()))).assign(
      change=lambda d: (d.regen - d.main).round(4)).to_string())
