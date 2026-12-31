"""Check file and column references, with two corrupt copies per page."""

from pathlib import Path
import csv


def valid(text, table):
    section = text.split("## Floors awaiting verification")[1].split("\n## ")[0]
    return f"`{table.as_posix()}`" in section and "`floor`" in section


for study in ("longitudinal_designs", "longitudinal_msm", "point_estimands"):
    table = Path(f"tests/canonical/few_cluster_{study}/point-floors.csv")
    page = Path(
        f"docs/technical-reference/method-evidence/few-cluster-{study.replace('_', '-')}.md"
    )
    text = page.read_text(encoding="utf8")
    with table.open() as stream:
        floors = [int(row["floor"]) for row in csv.DictReader(stream)]
    assert min(floors) < 40 and valid(text, table)
    assert not valid(text.replace(table.as_posix(), ""), table)
    assert not valid(
        text.replace(table.as_posix(), "point-floors-registered.csv"), table
    )
    print(study, len(floors), "entries, deletion and substitution detected")
