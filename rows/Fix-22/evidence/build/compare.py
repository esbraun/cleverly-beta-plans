"""Check each recorded draw matrix fingerprint against its BASE counterpart."""

from pathlib import Path

root = Path(__file__).parent
for case in ("ten", "large", "weight", "cluster"):

    def records(name: str, case: str = case) -> list[str]:
        return [
            line for line in (root / name).read_text().splitlines() if line.startswith(case + " ")
        ]

    before = records("before.txt")
    assert len(before) == 2 and before == records("after.txt")
    assert all(" 0 (6, 5) " in row for row in before)
    print(case, "both draw and standard error matrices match BASE")
