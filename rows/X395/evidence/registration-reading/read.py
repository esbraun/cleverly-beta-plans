"""From the workspace root, read both repositories without importing the runner."""
import ast
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

import pandas as pd
from scipy.stats import beta, binom

folder = Path("tmle/tests/canonical/static_arm_rr_interval")
source = Path("plans/rows/X395/evidence-review/study")
run = json.loads((folder / "run.json").read_text())
archive = folder / "rows.parquet"
assert hashlib.sha256(archive.read_bytes()).hexdigest() == run["rows_sha256"]
assert run["commit"] == "71983abf7815ff5bd6b3acbac898b8c2d8cf2fa7"
assert [run[k] for k in ("seed_root", "laws", "roles", "replicates")] == [395701, 4, 2, 4000]
assert (folder / "verdicts.csv").read_bytes() == (source / "verdicts.csv").read_bytes()
truth = dict(primary=95/99, median=95/99, fixed=936/990, ordinary=1/2)
timing = [line.split() for line in (source / "timing.txt").read_text().splitlines()
          if line.split()[0] in truth]
assert sorted((law, int(n)) for law, n, *_ in timing) == sorted((law, 8000) for law in truth)
cpu = sum(float(t[2]) for t in timing) / 3600
assert round(cpu, 2) == run["cpu_hours"]
rows = pd.read_parquet(archive)
assert len(rows) == 32000 and rows.smoke.eq(0).all()
assert set(rows.law) == set(truth) and set(rows.role) == {1, 2}
with (folder / "verdicts.csv").open(newline="") as f:
    records = list(csv.DictReader(f))
saved = {(v["law"], int(v["role"])): v for v in records}
assert len(saved) == len(records) == 8
cut = [int(binom.ppf(.995, 4000, p)) for p in (.92, .04, .03, .97)]
assert [cut[0]+1, cut[1], cut[2]+1, 3999-cut[3]] == [3724, 193, 150, 92]
print("CPU hours", cpu, "hash and runner verdicts match")
errors = []
for law, rr in truth.items():
    for role in (1, 2):
        cell = rows[(rows.law == law) & (rows.role == role)]
        assert sorted(cell.i) == list(range(1, 4001))
        labels, statuses = Counter(cell.label), Counter(cell.status)
        assert set(statuses) == {"influence_curve", "constant_arm_cell_plugin"}
        assert set(labels) == {"supported", "experimental"}
        hits = base = above = below = switches = reject = before = rescue = reverse = 0
        by_label = {k: [] for k in labels}
        lengths, ratios = [], []
        for r in cell.itertuples():
            endpoints = (r.low, r.high, r.old_low, r.old_high)
            if r.status != "influence_curve" or r.label == "failed":
                assert all(math.isnan(v) for v in (*endpoints, r.log_factor, r.rr_factor))
                assert not any((r.shown, r.switched, r.covered, r.base, r.above, r.below, r.reject))
                continue
            l, h, a, b = endpoints
            assert 0 < l <= a < b <= h < math.inf and (l == a or h == b)
            changed = (l, h) != (a, b)
            hit, old = l <= rr <= h, a <= rr <= b
            excludes = not l <= 1 <= h
            assert (r.shown, r.switched, r.covered, r.base, r.above, r.below, r.reject) == (
                1, changed, hit, old, l > rr, h < rr, excludes)
            hits += hit
            base += old
            above += l > rr
            below += h < rr
            switches += changed
            reject += excludes
            before += not a <= 1 <= b
            rescue += hit and not old
            reverse += old and not hit
            by_label[r.label].append((hit, old))
            lengths.append(math.log(h/l) / math.log(b/a))
            ratios.append((h-l)/(b-a))
            errors.extend([abs(lengths[-1]-r.log_factor), abs(ratios[-1]-r.rr_factor)])
        n = len(lengths)
        lost = 4000 - n
        exposure = lost + switches
        mean = math.fsum(lengths)/n
        checks = {}
        if role == 1:
            checks.update(coverage=hits >= 3724, above=above <= 193, below=below <= 193)
            if law == "primary":
                checks["length"] = math.fsum(x-1 for x in lengths)/n <= .25
            if law == "ordinary":
                checks["screen"] = exposure <= 92
        elif law == "ordinary":
            checks["universal"] = exposure > 92
        else:
            checks.update(rescue=rescue >= 150, containment=reverse == 0)
        result = dict(law=law, role=role, shown=n, hits=hits, coverage=hits/4000,
                      coverage_by_label={k: sum(x for x, _ in v)/len(v) for k,v in by_label.items()},
                      base_hits=base, lost=lost, exposure=exposure, conditional=hits/n,
                      labels=dict(labels), statuses=dict(statuses), above=above, below=below,
                      switches=switches, reject=reject/n, log_factor=mean,
                      rr_factor=math.fsum(ratios)/n, rescues=rescue, reverse=reverse,
                      failed=" ".join(k for k in checks if not checks[k]), passed=all(checks.values()))
        original = saved[law, role]
        assert result.keys() == original.keys()
        for k, v in result.items():
            raw = original[k]
            if isinstance(v, float):
                assert math.isclose(float(raw), v, rel_tol=1e-13, abs_tol=0), (k, raw, v)
            elif isinstance(v, dict):
                assert ast.literal_eval(raw) == v
            else:
                assert raw == str(v)
        assert result["passed"]
        print(result)
        supported = by_label["supported"]
        print("lower99", beta.ppf(.005, hits, 4001-hits), "shown supported n/base/hits",
              len(supported), sum(b for _,b in supported), sum(a for a,_ in supported),
              "reject base/new", before, reject, "gates", checks)
assert max(errors) < 1e-12
print("Max absolute factor difference", max(errors))
print("32,000 rows, 8 cells, 22 fields each agree, all gates pass")
