"""Distinguish table confirmation from agreement with the page."""
from pathlib import Path

folder = Path(__file__).parent
ledger = folder / "paragraphs.md"
values = {}
for line in (folder / "final-unresolved.txt").read_text().splitlines():
    fields = line.split()
    if fields and fields[0].isdigit():
        values[int(fields[0])] = " ".join(fields[1:])
maps = {11, 31, 36, 40, 49, 50, 54, 91}
confirmed_or_year = {166, 182, 198, 220, 318, 337, 399}
lines = ledger.read_text().splitlines()
for i, line in enumerate(lines):
    fields = line.split(" | ")
    if not line.startswith("| ") or not fields[0][2:].isdigit():
        continue
    key = int(fields[0][2:])
    if key not in values or key in confirmed_or_year or "Table check open" in line:
        continue
    note = " (family map only)" if key in maps else ""
    lines[i] = line[:-2] + ". Table check open for " + values[key] + note + " |"
ledger.write_text("\n".join(lines) + "\n")
print(sum("Table check open" in line for line in lines), "open table checks")
