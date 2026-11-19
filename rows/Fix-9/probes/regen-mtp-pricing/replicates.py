"""Per-replicate comparison of mtp-pricing replicates.parquet, origin/main vs regen 4956146b."""
import sys
import numpy as np, pandas as pd
m = pd.read_parquet(sys.argv[1]); r = pd.read_parquet(sys.argv[2])
k = ["implementation","scenario","estimand","replicate"]
j = m.merge(r, on=k, suffixes=("_m","_r"))
assert len(j) == len(m) == len(r)
j["d_est"] = (j.estimate_m - j.estimate_r).abs()
j["d_se"] = (j.std_error_m - j.std_error_r).abs()
j["d_init"] = (j.initial_estimate_m - j.initial_estimate_r).abs()
j["d_lo"] = (j.ci_lower_m - j.ci_lower_r).abs()
j["d_hi"] = (j.ci_upper_m - j.ci_upper_r).abs()
j["half_m"] = (j.ci_upper_m - j.ci_lower_m) / 2
j["half_r"] = (j.ci_upper_r - j.ci_lower_r) / 2
j["sym_m"] = ((j.ci_upper_m - j.estimate_m) - (j.estimate_m - j.ci_lower_m)).abs()
j["sym_r"] = ((j.ci_upper_r - j.estimate_r) - (j.estimate_r - j.ci_lower_r)).abs()
j["flip"] = j.covered_m != j.covered_r
g = j.groupby(["implementation","scenario"]).agg(
    max_d_est=("d_est","max"), max_d_se=("d_se","max"), max_d_init=("d_init","max"),
    max_d_lo=("d_lo","max"), max_d_hi=("d_hi","max"),
    width_ratio=("half_r", lambda s: (s / j.loc[s.index,"half_m"]).median()),
    max_asym_main=("sym_m","max"), max_asym_regen=("sym_r","max"),
    coverage_flips=("flip","sum"))
pd.set_option("display.width", 250)
print(g.to_string())
t5 = j[(j.implementation=="cleverly-mtp-pricing") & j.scenario.str.endswith("tau5") & j.estimand.str.contains("price_down")]
print("\ntau5 price_down cleverly: coverage flips by direction")
print(t5.groupby(["scenario","estimand"]).apply(lambda d: pd.Series({
  "main->regen covered": int((~d.covered_m & d.covered_r).sum()),
  "covered->missed": int((d.covered_m & ~d.covered_r).sum()),
  "median widen upper": float(((d.ci_upper_r-d.estimate_r)/(d.ci_upper_m-d.estimate_m)).median()),
  "median widen lower": float(((d.estimate_r-d.ci_lower_r)/(d.estimate_m-d.ci_lower_m)).median()),
  "min side ratio": float(np.minimum((d.ci_upper_r-d.estimate_r)/(d.ci_upper_m-d.estimate_m),(d.estimate_r-d.ci_lower_r)/(d.estimate_m-d.ci_lower_m)).min()),
})).to_string())
