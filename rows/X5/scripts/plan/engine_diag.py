"""Summarize the engine-solver diagnostics of ownsd.py pilots: per cell, the loop's pass tail, fits
at the cap, the largest inner Newton step count, and the inner solves that returned each failure
code (at the cap of 50, line search exhausted, non-finite step, singular Hessian), and failed
fits.  Usage: engine_diag.py <own6 file> [...]"""
import re, sys
tot = {"solves": 0, "cap": 0, "ls": 0, "nf": 0, "sing": 0}; worst = 0
for f in sys.argv[1:]:
    for l in open(f):
        if " R=" not in l:
            continue
        g = lambda pat: (re.search(pat, l).group(1) if re.search(pat, l) else "-")
        steps = int(g(r"max Newton steps per tilt (\d+)")); worst = max(worst, steps)
        e = re.search(r"(\d+) solves, at the cap (\d+), line search exhausted (\d+), non-finite step (\d+), singular-Hessian notes (\d+)", l)
        for k, v in zip(("solves", "cap", "ls", "nf", "sing"), map(int, e.groups())):
            tot[k] += v
        print(f"{' '.join(l.split()[:3]):22s} passes max {g(r'max passes (\d+)'):>5s} p99 {g(r'p99 (\d+)'):>4s} "
              f"at cap {g(r'at the cap of \d+ (\d+)'):>2s} | inner steps max {steps:3d}, at 50: {e.group(2)}, "
              f"ls exhausted {e.group(3)}, non-finite {e.group(4)}, singular Hessian {e.group(5)} | failed fits {g(r'failed fits (\d+)')}")
print(f"all cells: {tot['solves']} inner solves, largest step count {worst}, at the cap {tot['cap']}, "
      f"line search exhausted {tot['ls']}, non-finite {tot['nf']}, singular Hessian {tot['sing']}")
