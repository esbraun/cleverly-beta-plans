"""Add the declared margins and headline aggregates to the three X13 measured tables."""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")

from tests.studies.evidence.claims import thresholds  # noqa: E402
from tests.studies.evidence.registry import registered  # noqa: E402

ROOT = Path(r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
PAGES = ROOT / "docs/technical-reference/method-evidence"
ROW = re.compile(r"^\| `(?P<q>[^`]+)` \| (?P<v>[^|]+) \| (?P<s>[^|]+) \|$")

# Descriptions already used on published pages, first one wins.
described: dict[str, str] = {}
for page in sorted(PAGES.glob("*.md")):
    for line in page.read_text(encoding="utf-8").splitlines():
        match = ROW.match(line)
        if match and match.group("q") not in described:
            described[match.group("q")] = match.group("s").strip()

EXTRA = {
    "max_standardized_bias": "largest primary standardized bias",
    "min_coverage": "lowest primary coverage",
    "min_se_ratio_ci_lower": "lowest primary SE-ratio endpoint",
    "max_se_ratio_ci_upper": "highest primary SE-ratio endpoint",
}
for name, text in EXTRA.items():
    described.setdefault(name, text)

for record in registered():
    if "point-treatment-survival" not in record.slug:
        continue
    path = record.document_path
    lines = path.read_text(encoding="utf-8").split("\n")
    header = next(i for i, l in enumerate(lines) if l.strip() == "| quantity | value | source |")
    end = header + 2
    while end < len(lines) and lines[end].startswith("| `"):
        end += 1
    present = {ROW.match(l).group("q") for l in lines[header + 2 : end]}
    new = [f"| `{q}` | 0 | {described[q]} |" for q in EXTRA if q not in present]
    margins = sorted(k for k in thresholds(record) if k.startswith("margin:"))
    missing = [m for m in margins if m not in described]
    if missing:
        raise SystemExit(f"{record.slug}: no description for {missing}")
    new += [f"| `{m}` | 0 | {described[m]} |" for m in margins if m not in present]
    lines[end:end] = new
    path.write_bytes("\n".join(lines).encode("utf-8"))
    print(record.slug, "added", len(new))
