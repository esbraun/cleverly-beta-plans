"""X23: time the R reference runner on one replicate per scenario, single core."""

import pathlib
import subprocess
import time

from tests.studies.evidence.manifest import write_csv
from tests.studies import canonical_composite_drtmle as s

out = pathlib.Path("C:/Users/erics/Documents/Projects/cleverly-beta-plans/_x23_rtime")
out.mkdir(exist_ok=True)
samples, truths, _ = s.draw_and_fit(replicates=2, n=2000, n_jobs=1)
write_csv(samples, out / "samples.csv.gz", compression="gzip")
write_csv(truths, out / "truth.csv")
root = pathlib.Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x23/tests/canonical")
start = time.perf_counter()
subprocess.run(
    [
        "docker", "run", "--rm", "-e", "CLEVERLY_REFERENCE_CORES=1", "-e", "CLEVERLY_R_CORES=1",
        "-v", f"{out}:/work", "-v", f"{root}:/fixture:ro", "--entrypoint", "Rscript",
        "cleverly-drtmle-reference:538a3a2", "/fixture/drtmle_composite/run_study.R",
        "/work/samples.csv.gz", "/work/truth.csv", "/work/reference-results.csv",
    ],
    check=True,
)
print("R seconds for 6 fits:", round(time.perf_counter() - start, 1))
