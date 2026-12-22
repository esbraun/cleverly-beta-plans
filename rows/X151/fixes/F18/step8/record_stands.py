"""Record, for each study X151-F5/F18 can move without a reason to rerun, why its result stands.

Idempotent; run from the repository root of cleverly-tmle:

    PYTHONPATH=src:. python record_stands.py stands.json

``stands.json`` maps a study's slug to the reading of its paired probe. The script writes the row of
``tests/canonical/recorded-before.md`` and the note of the study's section. When another change
already has a row for the study, it adds this change to that row and leaves the note's paragraph,
with one sentence added, because the ledger holds one row per study.
"""

import hashlib
import json
import sys
from pathlib import Path

from tests.canonical.recorded_before import LEDGER, MARKER
from tests.canonical.reruns_pending import PAGES, is_pending, section
from tests.studies.evidence.registry import registered

URL = "https://github.com/esbraun/cleverly-tmle/blob/main/tests/canonical/recorded-before.md"
CHANGE = "X151's F5 and F18, the smaller sparse-arm leverage correction and the calibrated variance propensity"
MOVED = "standard errors, interval limits and coverage"
RECORDS = {record.slug: record for record in registered()}


def fill(text: str, width: int = 98) -> str:
    lines, line = [], ""
    for word in text.split():
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return "\n".join([*lines, line])


def main() -> None:
    facts = json.loads(Path(sys.argv[1]).read_text())
    combined = []
    for slug, reading in sorted(facts.items()):
        record = RECORDS[slug]
        path = record.artifact("manifest.json")
        name = path.parent.name
        assert not is_pending(name), slug
        text = LEDGER.read_text()
        row = next(
            (x for x in text.splitlines() if x.startswith(f"| `{name}` |")), None
        )
        if row and CHANGE in row:
            continue
        page = PAGES / Path(record.document).name
        start, stop = section(page, record.anchor)
        lines = page.read_text().splitlines()
        if row:
            cells = row.strip("| ").split(" | ")
            cells[3] += f"; {CHANGE}"
            cells[4] = f"{cells[4]}; {MOVED}"
            cells[5] = f"{cells[5]}; {reading}"
            LEDGER.write_text(text.replace(row, "| " + " | ".join(cells) + " |"))
            at = next(i for i in range(start, stop) if lines[i].startswith(MARKER))
            end = next(
                i for i in range(at, stop + 1) if i == stop or not lines[i].strip()
            )
            also = f"It also predates {CHANGE}: {reading}."
            lines[end:end] = fill(also).splitlines()
            combined.append(slug)
        else:
            sha = hashlib.sha256(path.read_bytes()).hexdigest()
            LEDGER.write_text(
                text.rstrip("\n")
                + f"\n| `{name}` | `{sha}` | `{page.name}#{record.anchor}` | {CHANGE} | {MOVED}"
                f" | {reading} |\n"
            )
            note = (
                fill(
                    f"{MARKER}** {CHANGE}. {reading[0].upper()}{reading[1:]}, so the result stands."
                )
                + f"\nThe [recorded-before ledger]({URL})\nidentifies the recorded run."
            )
            lines[start + 1 : start + 1] = ["", *note.splitlines()]
        page.write_text("\n".join(lines) + "\n")
    print(f"{len(facts)} studies; joined to another change's row: {combined}")


if __name__ == "__main__":
    main()
