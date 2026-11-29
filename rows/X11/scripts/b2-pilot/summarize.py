"""Summarize the b2 pilot: per arm, SE ratio, standardized bias, coverage, untargeted readings."""

import glob
import json
import sys

import numpy as np
from scipy.stats import norm

rows = [json.loads(line) for path in glob.glob(sys.argv[1] + "/*.jsonl") for line in open(path)]
arms = {}
for row in rows:
    arms.setdefault((row["pseudo"], row["mutation"]), []).append(row)
z = norm.ppf(0.975)
for key, group in sorted(arms.items()):
    ok = [r for r in group if "error" not in r]
    err = np.array([r["psi"] - r["truth"] for r in ok])
    se = np.array([r["se"] for r in ok])
    unt = np.array([r["untargeted"] - r["truth"] for r in ok])
    cover = np.mean(np.abs(err) <= z * se)
    sd = err.std(ddof=1)
    print(key, "draws", len(group), "failed", len(group) - len(ok),
          "checked", min(r["rule_rows_checked"] for r in ok), "solver", sum(r["solver_warnings"] for r in ok))
    print("   SE ratio %.4f  bias/SD %.4f  coverage %.4f  shrunk0.8 cov %.4f" % (
        np.mean(se) / sd, err.mean() / sd, cover, np.mean(np.abs(err) <= z * 0.8 * se)))
    print("   untargeted bias/SD(pos) %.4f  displacement %.4f  oracle/se %.3f  sec %.2f" % (
        unt.mean() / sd, (unt.mean() - err.mean()) / sd,
        np.mean([r["oracle_se"] for r in ok]) / np.mean(se), np.mean([r["seconds"] for r in ok])))
