"""Take out one term of the forecast at a time and run the projection tests.

Usage: python mutate.py <scratch tree> [fixed]"""
import os, re, subprocess, sys
T = sys.argv[1]; P = T + "/src/cleverly/estimators/_memory.py"; Q = T + "/src/cleverly/estimators/tmle.py"
M = {
 "shared design per draw": (P, "retained = generic + c.repeats * (design + spec", "retained = generic + c.repeats * (0 + spec"),
 "earlier levels": (P, "spec.levels * level) + spec.levels * pooled", "level) + spec.levels * pooled"),
 "pooled repeat curves": (P, "pooled = 8 * n * p * (1 + len(spec.strata)) if c.repeats > 1 else 0", "pooled = 0"),
 "row record": (P, "rows * min(2 * p, triangle) + ", ""),
 "cluster record": (P, " + units * triangle)", ")"),
 "strata targeting": (P, "targeting = covariates + 3 * stacked", "targeting = covariates"),
 "stratified ratio extra": (P, "targeting += stacked + n * p", "pass"),
 "strata covariates": (P, "            covariates += stacked\n", ""),
 "coefficient solve": (P, "8 * (covariates + solve + n * p) - level", "0"),
 "row tile": (P, "tile = b * (6 * p + 7 * p * p)", "tile = 0"),
 "cluster roots": (P, "roots = b * (p * p + 4 * p) + self.root_matrices * p * p", "roots = 0"),
 "fold totals": (P, "totals = (2 * self.folds + 1) * p * p", "totals = 0"),
 "largest cluster in block": (P, "b = min(n, max(_block_rows(1, p, p), self.largest_cluster))", "b = min(n, _block_rows(1, p, p))"),
 "band term": (P, "spec.band_workspace(n, p, c.n_multiplier) if c.band", "0 if c.band"),
 "band multiplier block": (P, "8 * (u * rows + draws) + scratch", "scratch"),
 "band charged for replicate weights": (Q, "and data.replicates is None  # Design reference df excludes a band.", ""),
 "leverage flag for replicate weights": (Q, ' and data.replicates is None,\n            )', ",\n            )"),
 "validation": (P, "peak = max(validation, nuisance,", "peak = max(nuisance,"),
 "bootstrap phase": (P, "projection, band, bootstrap)\n    return", "projection, band)\n    return"),
 "bootstrap workers active": (P, "results + active * live", "results + live"),
 "bootstrap projection work": (P, "worker_level + worker.workspace(m, p, resampled=True)", "0"),
 "bootstrap rows = n": (P, "m = spec.clusters * spec.largest_cluster if spec.cluster_bootstrap else n", "m = n"),
 "levels passed to preview": (Q, "levels=len(levels) if self.effect_modification is not None else 1,", "levels=1,"),
}
if len(sys.argv) > 2:
    del M["bootstrap rows = n"]
    M |= {"bootstrap rows = n": (P, "m = spec.resampled_rows if spec.cluster_bootstrap else n", "m = n"),
         "bootstrap rows = J * largest": (P, "bound = min(bound, largest * (count", "bound = min(bound, 1e99 + largest * (count"),
         "ratio's previous submodel": (P, "            targeting += covariates\n", "            pass\n")}
import signal; signal.signal(signal.SIGTERM, lambda *a: sys.exit(1))
for name, (f, a, b) in list(M.items())[int(os.environ.get("FROM", 0)):]:
    s = open(f).read()
    if s.count(a) != 1: print("NOT APPLIED", name, s.count(a)); continue
    open(f, "w").write(s.replace(a, b))
    try:
        q = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider", "tests/unit/test_point_memory_guard.py"], cwd=T, env=dict(os.environ, PYTHONPATH=T + "/src"), capture_output=True, text=True)
        bad = re.findall(r"^(?:FAILED|ERROR) \S+::(\S+)", q.stdout, re.M)
        print("caught  " if q.returncode else "SURVIVED", name, bad[:1], flush=True)
    finally: open(f, "w").write(s)
