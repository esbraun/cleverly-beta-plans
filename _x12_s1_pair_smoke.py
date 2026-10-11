"""X12 D1 smoke for S1: few replicates, the 1e-6 pairing gate on the one-fold scenarios. Not committed."""

import subprocess
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

WT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x12")
sys.path.insert(0, str(WT))
sys.path.insert(0, str(WT / "src"))
import cleverly  # noqa: E402

assert "beta-x12" in cleverly.__file__, cleverly.__file__
from tests.studies import canonical_policy_point_mtp as study  # noqa: E402

warnings.simplefilter("ignore")
OUT = Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x12_s1_smoke_out")
OUT.mkdir(exist_ok=True)
replicates = int(sys.argv[1]) if len(sys.argv) > 1 else 2
n = int(sys.argv[2]) if len(sys.argv) > 2 else study.PRIMARY_N
start = time.perf_counter()
samples, truths, rows = study.draw_and_fit(replicates=replicates, n=n, n_jobs=1)
python_seconds = time.perf_counter() - start
samples.to_csv(OUT / "samples.csv.gz", index=False, compression="gzip", lineterminator="\n")
truths.to_csv(OUT / "truth.csv", index=False, lineterminator="\n")
rows.to_csv(OUT / "cleverly.csv", index=False, lineterminator="\n")
start = time.perf_counter()
subprocess.run(
    [
        "docker", "run", "--rm", "-e", "CLEVERLY_R_CORES=1",
        "-v", f"{OUT}:/work",
        "-v", f"{WT / 'tests' / 'canonical'}:/fixture:ro",
        "--entrypoint", "Rscript", "cleverly-lmtp-crossfit:1.5.4",
        "/fixture/policy_point_mtp_runner.R",
        "/work/samples.csv.gz", "/work/truth.csv", "/work/lmtp.csv",
    ],
    check=True,
)
r_seconds = time.perf_counter() - start
reference = pd.read_csv(OUT / "lmtp.csv", float_precision="round_trip")
merged = rows.merge(reference, on=["scenario", "replicate", "estimand"], suffixes=("_py", "_r"))
merged["diff"] = merged["estimate_py"] - merged["estimate_r"]
merged["se_diff"] = merged["std_error_py"] - merged["std_error_r"]
merged["init_diff"] = merged["initial_estimate_py"] - merged["initial_estimate_r"]
pd.set_option("display.width", 200)
print(merged[["scenario", "replicate", "estimand", "estimate_py", "diff", "se_diff", "init_diff"]].to_string())
for scenario, group in merged.groupby("scenario"):
    print(scenario, "max |diff|", float(np.max(np.abs(group["diff"]))))
print(f"python {python_seconds:.1f}s for {replicates}, R {r_seconds:.1f}s")
