"""Run from checkout parent. Record direct pricing, plan and warning routes at BASE."""

from pathlib import Path
import re

root = Path("tmle/src/cleverly")
pat = re.compile(
    r"\b(?:fit_seconds|cost_checked|cost_checked_call|cost_lines|warning_text|price_checks|_price_sizes|_size_into|design_shape|total_suppressed|_cost\.COSTS|screened\(|def planned_fits)\b"
)
for p in sorted(root.rglob("*.py")):
    hits = [
        (i, m[0])
        for i, l in enumerate(p.read_text().splitlines(), 1)
        if (m := pat.search(l))
    ]
    if hits:
        print(p.relative_to(root), *(f"{i}/{v}" for i, v in hits))
