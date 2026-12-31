"""Compare frozen readers, declarations and registry by slug, never by ordinal."""

import csv
from collections import Counter
import subprocess
from pathlib import Path
import cleverly
from tests.studies.evidence.registry import registered

here = Path(__file__).resolve().parents[1]
root = Path(cleverly.__file__).resolve().parents[2]
print(root.name + "/src/cleverly/__init__.py")


def git(*args):
    return subprocess.check_output(
        ["git", "-C", root, *args], text=True, encoding="utf8"
    )


print(git("rev-parse", "HEAD").strip())
rows = list(csv.DictReader((here / "replay_gates.csv").open(encoding="utf8")))
old = {r["study"] for r in rows}
records = {r.slug: r for r in registered()}
floors = {
    "few-cluster-longitudinal-designs",
    "few-cluster-longitudinal-msm",
    "few-cluster-point-estimands",
}
print(
    "registered",
    len(records),
    "new",
    sorted(records.keys() - old - floors),
    "missing",
    sorted(old - records.keys()),
)
changed = set(
    git("diff", "--name-only", "3447345d", "HEAD", "--", "tests/studies").splitlines()
)


def module(m):
    return m.replace(".", "/") + ".py" if m else ""


for slug, record in records.items():
    if slug in floors:
        continue
    paths = {module(record.runner_module), module(record.properties_module)}
    if paths & changed or slug not in old:
        print(
            slug,
            sorted(paths & changed),
            len(record.scenarios),
            sum(map(len, record.property_cells.values())),
        )
readers = Counter(r["reader"].split(":")[0] for r in rows if r["gate"] != "scope")
print("changed reader references", [(k, n) for k, n in readers.items() if k in changed])
print("missing reader files", [k for k in readers if not (root / k).is_file()])
print(
    "gates",
    Counter(
        (r["class"], r["state"]) for r in rows if r["gate"] not in ("scope", "report")
    ),
)
for reports in (False, True):
    n = sum(
        int(r[k] or 0)
        for r in rows
        if reports or r["gate"] != "report"
        for k in ("fits", "pair_fits")
    )
    print(
        "frozen projection including reports",
        reports,
        n,
        "fits",
        round(0.1 * n / 3600, 2),
        round(1.1 * n / 3600, 2),
        "CPU-hours",
    )
