"""Mark the X151-F5 fix targets as "Rerun pending". Idempotent; run from the repository root.

    PYTHONPATH=src:. python mark_pending.py

Writes the ledger rows, the opening note of each study's section, the grid row's limitation,
one label per study on each reader page that cites it, and ``RERUNS_PENDING``.
"""

import hashlib
import json
import re
from pathlib import Path

import cleverly._reruns_pending as runtime
import tests.unit.test_reruns_pending as gate
from tests.canonical.reruns_pending import section
from tests.studies.evidence.registry import registered

LEDGER_URL = "https://github.com/esbraun/cleverly-tmle/blob/main/tests/canonical/reruns-pending.md"
CHANGE = (
    "the smaller sparse-arm leverage correction and the calibrated variance propensity"
)
WIDE = "interval coverage and standard errors"
#: slug -> (what reads red and why the change is meant to fix it, moved, name on reader pages)
STUDIES = {
    "few-cluster-point-estimands": (
        "Its over-wide cells rest on a larger sparse-arm leverage correction than the package "
        "now applies.", "clustered " + WIDE, "the few-cluster floors"),
    "few-cluster-arm-means": (
        "Its over-wide cells rest on a larger sparse-arm leverage correction than the package "
        "now applies.", "clustered " + WIDE, "the few-cluster floors"),
    "few-cluster-floor-tmle": (
        "Its over-wide cells rest on a larger sparse-arm leverage correction than the package "
        "now applies.", "clustered " + WIDE, "the few-cluster floors"),
    "few-cluster-floor-stacked": (
        "Its over-wide cells rest on a larger sparse-arm leverage correction than the package "
        "now applies.", "clustered " + WIDE, "the few-cluster floors"),
    "few-cluster-fold-variance": (
        "Its over-wide cells rest on a larger sparse-arm leverage correction than the package "
        "now applies.", "clustered " + WIDE, "the fold cluster variance"),
    "canonical-stratified-drtmle": (
        "Its red standard error comparison in stratum 2 rests on a larger sparse-arm leverage "
        "correction than the package now applies.", WIDE, "stratified DR-TMLE"),
    "case-control-known-prevalence": (
        "Its over-wide cells rest on a larger sparse-arm leverage correction than the package "
        "now applies.", WIDE, "the case-control TMLE"),
    "case-control-known-prevalence-small": (
        "Its over-wide rows rest on a larger sparse-arm leverage correction than the package "
        "now applies.", WIDE, "the case-control TMLE"),
    "clustered-unequal-cvtmle": (
        "Its over-wide cells rest on a larger sparse-arm leverage correction than the package "
        "now applies.", "clustered " + WIDE, "unequal clusters"),
    "ctmle-oat-per-arm-parametric": (
        "Its one over-wide cell rests on a larger sparse-arm leverage correction than the "
        "package now applies.", WIDE, "the parametric per-arm C-TMLE"),
    "learner-assessment-point": (
        "Its red row rests on a larger sparse-arm leverage correction than the package now "
        "applies.", "standard errors and the readings built on them", "the learner readings"),
    "learner-assessment-reassignment": (
        "Its red cell rests on a larger sparse-arm leverage correction than the package now "
        "applies.", "standard errors and the readings built on them", "the reassignment readings"),
    "stacked-mar-arm-indexed-cvtmle": (
        "Its over-wide cells rest on a larger sparse-arm leverage correction than the package "
        "now applies.", WIDE, "the missing-outcome CV-TMLE"),
    "canonical-multi-arm-tmle": (
        "A paired probe of 300 draws under both versions projects one standard error comparison "
        "just over its bound after the change.", WIDE, "the ordinary multi-arm TMLE"),
    "omitted-variable-bound-plugin-se": (
        "A paired probe of 399 draws under both versions projects one calibration cell, the upper "
        "bound of the ATC in the unbalanced law, just past its bound after the change.",
        "standard errors and coverage of the bounds", "the plug-in omitted-variable study"),
}  # fmt: skip
RECORDS = {record.slug: record for record in registered()}


def fill(text: str, width: int = 98) -> str:
    lines, line = [], ""
    for word in text.split(" "):
        if line and len(line) + 1 + len(word) > width:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return "\n".join([*lines, line])


def names(items: list[str]) -> str:
    items = list(dict.fromkeys(items))
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def ledger() -> None:
    text = gate.LEDGER.read_text()
    for slug, (_, moved, _) in STUDIES.items():
        record = RECORDS[slug]
        path = record.artifact("manifest.json")
        if f"| `{path.parent.name}` |" in text:
            continue
        sha = hashlib.sha256(path.read_bytes()).hexdigest()
        text = text.rstrip("\n") + (
            f"\n| `{path.parent.name}` | `{sha}` | `{Path(record.document).name}#{record.anchor}`"
            f" | {moved} | fix 6 |\n"
        )
    gate.LEDGER.write_text(text)


def sections() -> None:
    for slug, (why, _, _) in STUDIES.items():
        record = RECORDS[slug]
        page = gate.PAGES / Path(record.document).name
        start, stop = section(page, record.anchor)
        lines = page.read_text().splitlines()
        if any("**Rerun pending" in line for line in lines[start:stop]):
            continue
        note = (
            fill(f"**Rerun pending.** {why}")
            + f"\nThe [rerun ledger]({LEDGER_URL})\nidentifies the recorded run."
        )
        lines[start + 1 : start + 1] = ["", *note.splitlines()]
        page.write_text("\n".join(lines) + "\n")


def grid() -> None:
    wanted = {RECORDS[slug].name for slug in STUDIES}
    out = []
    for line in gate.GRID.read_text().splitlines():
        cells = line.split(" | ")
        if (
            len(cells) > 2
            and cells[1].strip() in wanted
            and "Rerun pending" not in line
        ):
            assert line.endswith(" |")
            line = f"{line[:-2].rstrip('.')}. **Rerun pending.** |"
        out.append(line)
    gate.GRID.write_text("\n".join(out) + "\n")


LABEL = re.compile(r"\*\*Rerun pending\*\* for ((?:[^.|])+?)\.", re.S)


def readers() -> None:
    stems = {Path(RECORDS[slug].document).stem: STUDIES[slug][2] for slug in STUDIES}
    for page in gate._reader_pages():
        if page in gate.RULE_PAGES:
            continue
        text, seen = gate._read(page), set()
        changes: list[tuple[str, str]] = []
        for paragraph in gate._paragraphs(text):
            cited = [
                m[1] for m in gate.EVIDENCE_LINK.finditer(paragraph) if m[1] in stems
            ]
            fresh = [stem for stem in dict.fromkeys(cited) if stem not in seen]
            if not fresh:
                continue
            seen.update(fresh)
            wanted = [stems[stem] for stem in fresh]
            label = LABEL.search(paragraph)
            if label:
                said = " ".join(label[1].split())
                missing = [name for name in dict.fromkeys(wanted) if name not in said]
                if missing:
                    old = re.split(r", | and ", said)
                    new = f"**Rerun pending** for {names([*old, *missing])}."
                    changes.append(
                        (
                            paragraph,
                            paragraph[: label.start()] + new + paragraph[label.end() :],
                        )
                    )
                continue
            tail = f"**Rerun pending** for {names(wanted)}."
            if paragraph.lstrip().startswith("|"):
                body = paragraph.rstrip().removesuffix("|").rstrip()
                changes.append((paragraph, f"{body.rstrip('.')}. {tail} |"))
            else:
                changes.append((paragraph, f"{paragraph.rstrip()}\n{fill(tail)}"))
        if not changes:
            continue
        if page.suffix == ".ipynb":
            raw = page.read_text()
            for old, new in changes:
                a, b = (
                    json.dumps(old, ensure_ascii=False),
                    json.dumps(new, ensure_ascii=False),
                )
                book = json.loads(raw)
                hits = 0
                for cell in book["cells"]:
                    source = "".join(cell["source"])
                    if cell["cell_type"] == "markdown" and old in source:
                        cell["source"] = source.replace(old, new).splitlines(
                            keepends=True
                        )
                        hits += 1
                assert hits == 1, (page, a[:60], b[:60])
                raw = json.dumps(book, indent=1, ensure_ascii=False) + "\n"
            page.write_text(raw)
        else:
            raw = page.read_text()
            for old, new in changes:
                assert raw.count(old) == 1, (page, old[:80])
                raw = raw.replace(old, new)
            page.write_text(raw)


def package() -> None:
    path = Path(runtime.__file__)
    text = path.read_text()
    match = re.search(r"RERUNS_PENDING: Final.*?\{\n(.*?)    \}\n\)", text, re.S)
    assert match
    rows = dict(re.findall(r'"([\w-]+)":\s+\(?\s*"([^"]+)"', match[1]))
    marked = re.findall(r'"([\w-]+)": SPARSE_ARM_VARIANCE', match[1])
    rows.update(dict.fromkeys(marked, CHANGE))
    for slug in STUDIES:
        rows.setdefault(slug, CHANGE)
    body = "".join(
        f'        "{slug}": SPARSE_ARM_VARIANCE,\n'
        if clause == CHANGE
        else f'        "{slug}": "{clause}",\n'
        for slug, clause in sorted(rows.items())
    )
    text = text[: match.start(1)] + body + text[match.end(1) :]
    if marked:
        path.write_text(text)
        return
    constant = (
        "#: The change of X151's F5 and F18, as a clause.\n"
        "SPARSE_ARM_VARIANCE: Final[str] = (\n"
        '    "the smaller sparse-arm leverage correction and the calibrated variance propensity"\n'
        ")\n\n"
    )
    text = text.replace(
        "#: Each registered study whose rerun",
        constant + "#: Each registered study whose rerun",
    )
    text = text.replace(
        '"RERUNS_PENDING", "WINDOW_FIT"',
        '"RERUNS_PENDING", "SPARSE_ARM_VARIANCE", "WINDOW_FIT"',
    )
    path.write_text(text)


for step in (ledger, sections, grid, readers, package):
    step()
