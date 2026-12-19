"""Cross-reference every previous major and blocker against the pinned checkout."""
from pathlib import Path
import re
import subprocess
import random

random.seed(1912)
plans = Path(__file__).resolve().parents[4]
src = plans.parent / "efa-src"
if not src.exists():
    src = Path("/workspace/cleverly-tmle")
pin = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
old = plans / "external-review/library-audit-2026-12-06"
records = {}
for f in sorted((old / "findings").glob("X*.md")):
    body = f.read_text(encoding="utf-8")
    match = re.search(r"^.*?severity.{0,15}?(blocker|major|minor|nit)", body, re.I | re.M)
    if match and match[1].lower() in {"blocker", "major"}:
        records[f.stem] = (match[1].lower(), body)
print("expected 33 blockers and 82 majors, observed",
      [sum(v[0] == k for v in records.values()) for k in ("blocker", "major")])
files = {p.name for p in old.rglob("*.py")}
refs = subprocess.check_output(
    ["git", "-C", str(src), "grep", "--threads=1", "-E", r"X1[4-8][0-9]-F",
     pin, "--", "tests/unit/test_*.py"], encoding="utf8")
for key, (severity, body) in records.items():
    cited = set(re.findall(r"[\w.-]+\.py\b", body)) & files
    tests = sorted({s.split(":")[1].split("/")[-1][5:-3] for s in refs.splitlines()
                    if re.search(key + r"\b", s)})
    print(key, severity, ",".join(sorted(cited)) or "-", ",".join(tests) or "-")
