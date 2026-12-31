"""Read the registered declarations, committed manifests and small result tables."""

import csv, json, re, subprocess
from pathlib import Path
from collections import Counter
from functools import cache
from tests.studies.evidence.registry import registered

repo = Path("tmle").resolve()
tracked = set(
    subprocess.check_output(
        ["git", "-C", str(repo), "ls-files"], text=True
    ).splitlines()
)
pattern = re.compile(r"\b(Incremental|FittedPolicy|DoseQuantile|SupportBoundary)\b")


@cache
def kinds(path):
    if not path.startswith("tests/") or not path.endswith(".py"):
        return set()
    if path not in tracked or not (repo / path).exists():
        print("missing module", rec.slug, path)
        return set()
    return set(pattern.findall((repo / path).read_text(encoding="utf8")))


counts = Counter()
for rec in registered():
    directory = rec.artifacts.resolve()
    name = directory.relative_to(repo).as_posix()
    manifest = directory / "manifest.json"
    counts["studies"] += 1
    counts["declared scenarios"] += len(rec.scenarios)
    if not manifest.exists():
        print("missing manifest", rec.slug, name)
        continue
    assert name + "/manifest.json" in tracked
    m = json.loads(manifest.read_text(encoding="utf8"))
    mods = m.get("study_module_sha256", {})
    if not mods:
        print("no modules", rec.slug)
    flags = set().union(*(kinds(path) for path in mods))
    tier = ("T" if "Incremental" in flags else "") + (
        "D" if flags - {"Incremental"} else ""
    )
    counts["manifest " + tier] += 1
    if tier == "TD":
        print("inspect", rec.slug, [path for path in mods if kinds(path)])
    rows = 0
    for f in directory.glob("*.csv"):
        if name + "/" + f.name not in tracked or f.stat().st_size > 2_000_000:
            continue
        with f.open(encoding="utf-8-sig", newline="") as h:
            for row in csv.DictReader(h):
                rows += 1
                words = " ".join(str(x) for x in row.values()).lower()
                if re.search("incremental|odds.?tilt", words) and re.search(
                    "tuned|fitted.?policy|fold.?average|dose.?quantile|support.?boundary",
                    words,
                ):
                    counts["row hits " + rec.slug] += 1
    counts["csv rows " + tier] += rows
    if not rows:
        print("no csv", rec.slug)
print(counts)
