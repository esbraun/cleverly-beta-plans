"""Read declarations and committed summary tables only, without running studies."""

import csv, re
from pathlib import Path
from tests.studies.evidence.registry import registered

pattern = re.compile(
    r"\b(?:CostWarning|default_core_hours|member_core_hours|unpriced_members|unpriced_fits|priced_fits|planned_fits|total_suppressed|learners\._cost|cost_lines|warning_text)\b"
)
studies = registered()
hits = []
rows = 0
sources = set()
missing = []
for s in studies:
    p = s.artifact("summary.csv")
    if not p.is_file():
        missing.append(s.slug)
        continue
    with p.open(newline="") as f:
        reader = csv.reader(f)
        header = next(reader)
        if pattern.search(" ".join(header)):
            hits.append(s.slug)
        rows += sum(1 for _ in reader)
    sources.update(
        m for m in s.modules if m.startswith("tests/studies/") and m.endswith(".py")
    )
    sources.update(
        m.replace(".", "/") + ".py" for m in (s.runner_module, s.properties_module)
    )
print(
    "registered",
    len(studies),
    "summary rows",
    rows,
    "absent",
    missing,
    "price fields",
    hits,
)
print("study source paths", len(sources))
print(
    "direct pricing references in current study tree",
    [
        (p.name, i)
        for p in Path("tmle/tests/studies").rglob("*.py")
        for i, l in enumerate(p.read_text().splitlines(), 1)
        if pattern.search(l)
    ],
)
