"""X12 Q1 rename: shifts= -> policies=, ey_shift -> ey_policy, ShiftSet -> PolicySet, ...

Mechanical identifier renames only; prose is reviewed by hand afterwards.
Run from the worktree root. Prints every file changed with a count.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(sys.argv[1])

RULES: list[tuple[str, str]] = [
    (r"\bShiftSet\b", "PolicySet"),
    (r"\bTestTheShiftSet\b", "TestThePolicySet"),
    (r"\bShiftSupport\b", "PolicySupport"),
    (r"\bcheck_shift_support\b", "check_policy_support"),
    (r"ey_shift", "ey_policy"),
    (r"ate_shift", "ate_policy"),
    (r"\bshift_means\b", "policy_means"),
    (r"\b_?shift_reference\b", None),  # handled below
    (r"\b_SHIFT_ID\b", "_POLICY_ID"),
    (r"\bshifts=", "policies="),
    (r"\bshifts\s*=\s*", None),  # keyword with spaces: handled below
    (r"\binterventions\.shift\b", "interventions.policy"),
    (r"\binterventions/shift\.py\b", "interventions/policy.py"),
    (r"from \.shift import", "from .policy import"),
    (r"\.shifts\b", ".policies"),
]


def rewrite(text: str) -> tuple[str, int]:
    total = 0
    for pattern, replacement in RULES:
        if replacement is None:
            continue
        text, count = re.subn(pattern, replacement, text)
        total += count
    text, count = re.subn(r"\b(_?)shift_reference\b", r"\1policy_reference", text)
    total += count
    return text, total


SKIP_PARTS = {".venv", "_build", "reviews", ".git", "__pycache__", ".nox"}
SUFFIXES = {".py", ".md", ".rst", ".ipynb", ".R", ".toml", ".txt", ".cfg"}
SKIP_FILES = {
    "tests/prose-report.md",
    "docs/roadmap.md",  # roadmap edits are deferred to after F1 lands
}

changed = 0
for path in sorted(ROOT.rglob("*")):
    if not path.is_file() or path.suffix not in SUFFIXES:
        continue
    rel = path.relative_to(ROOT).as_posix()
    if set(path.relative_to(ROOT).parts) & SKIP_PARTS or rel in SKIP_FILES:
        continue
    if rel.startswith("tests/canonical/") and path.suffix not in {".py", ".R", ".md"}:
        continue
    raw = path.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        continue
    new, count = rewrite(text)
    if count:
        path.write_bytes(new.encode("utf-8"))
        changed += 1
        print(f"{count:4d} {rel}")
print("files changed:", changed)
