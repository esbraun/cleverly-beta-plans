"""Apply one mutation to a copy of src/ and run the functionals tests against it."""
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path("/home/user/x6-c")
ROOT = Path("/tmp/claude-0/x6-c-review/mut")

MUTATIONS = {
    # restricted weights stop truncating the last step at tau
    "M1_no_tau_cut": (
        "survival/_targeting.py",
        "upper = np.minimum(np.append(grid[1:], np.inf), tau)",
        "upper = np.append(grid[1:], tau)",
    ),
    # the direction drops the cross-cause terms: each cause's hazard sees only its own target
    "M2_no_cross_cause": (
        "survival/_targeting.py",
        """        shared = (weighted_f - evaluation.incidence[a] * own[:, None, :]).sum(axis=0)
        shared = shared / evaluation.survival[a]
        for l in range(J):
            out[a, l] = problem.weight[a] * (own[l][None, :] - shared)""",
        """        shared = (weighted_f - evaluation.incidence[a] * own[:, None, :])
        shared = shared / evaluation.survival[a]
        for l in range(J):
            out[a, l] = problem.weight[a] * (own[l][None, :] - shared[l])""",
    ),
    # RMST's curve keeps only the first cause's RMTL curve
    "M3_rmst_one_cause": (
        "survival/result.py",
        "np.sum([ic[:, (a * J + j) * Q + q] for j in range(J)], axis=0),",
        "np.sum([ic[:, (a * J + j) * Q + q] for j in range(1)], axis=0),",
    ),
    # the grid stops at the last target time even when tau lies beyond it
    "M6_no_grid_extension": (
        "survival/engine.py",
        "last = max(end for end, _, _ in ends)",
        "last = self.horizons[-1]",
    ),
    # a fit with one restricted horizon labels its risks as before
    "M7_support_moves": (
        "survival/result.py",
        "elif restricted_horizons and not restricted:",
        "elif False:",
    ),
}

name = sys.argv[1]
tests = sys.argv[2:] or ["tests/unit/test_continuous_survival_functionals.py"]
path, old, new = MUTATIONS[name]
target = ROOT / name
if target.exists():
    shutil.rmtree(target)
shutil.copytree(REPO / "src", target / "pkg", ignore=shutil.ignore_patterns("__pycache__"))
file = target / "pkg/cleverly" / path
text = file.read_text()
assert text.count(old) == 1, (name, text.count(old))
file.write_text(text.replace(old, new))
env = {"PYTHONPATH": f"{target / 'pkg'}:{REPO}", "PATH": "/usr/bin:/bin", "HOME": "/root"}
proc = subprocess.run(
    [str(REPO / ".venv/bin/python"), "-m", "pytest", "-q", "-x", "-p", "no:cacheprovider",
     "-n", "1", *tests, "-W", "ignore"],
    cwd=REPO, env=env, capture_output=True, text=True,
)
lines = proc.stdout.strip().splitlines()
fails = [l for l in lines if l.startswith("FAILED") or "passed" in l or "failed" in l]
print(name, "exit", proc.returncode, *fails[-4:], sep="\n  ")
