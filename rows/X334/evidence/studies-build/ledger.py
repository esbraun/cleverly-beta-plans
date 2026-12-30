"""Add a pinned row and the matching section note only when its reading is settled."""

from pilot import out, pd
from tests.canonical.recorded_before import dated, LEDGER, MARKER
from tests.canonical.reruns_pending import pending, section
from tests.studies.evidence.registry import registered
import hashlib
from pathlib import Path

slugs = set(pd.read_csv(out.parent / "registered-margins.csv").study) - {
    "hazard-time-varying-multinode",
    "mtp-policy-variance",
}
names = {r.slug: r for r in registered()}
lines = LEDGER.read_text(encoding="utf8").splitlines()
old = dated()
log = []
for slug in sorted(slugs):
    r = names[slug]
    path = r.artifacts / "manifest.json"
    key = r.artifacts.name
    page = Path(r.document)
    status = "single decision"
    note = "For one treatment decision the variance adjustment is unchanged by the flag. The earlier review found no reversal of a standard error verdict."
    if (out / f"cost-{slug}.csv").exists():
        reading = out / f"read-{slug}.csv"
        if not reading.exists():
            print(slug, "awaiting reading")
            continue
        d = pd.read_csv(reading)
        if (
            d.after.isin(["open", "over budget"]).any()
            or (d.before.astype(str) != d.after.astype(str))
            .where(d.after != "rev 15 stands", False)
            .any()
        ):
            print(slug, "open")
            continue
        status = "refitted"
        note = "Recomputing the affected gates on the committed draws with the flag left their verdicts unchanged."
    if key in pending():
        print(slug, "pending")
        continue
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    change = "X334 adjusts intervals for differences between means that share observations or have correlation above .3."
    move = "Contrast limits, standard errors and coverage can change."
    msg = change + " " + move + " " + note
    start, end = section(page, r.anchor)
    doc = page.read_text(encoding="utf8").splitlines()
    idx = next((i for i, line in enumerate(lines) if line.startswith("| `" + key + "` |")), None)
    loc = next((i for i in range(start + 1, end) if doc[i].startswith(MARKER)), None)
    if idx is None:
        lines.append(
            f"| `{key}` | `{digest}` | `{page.name}#{r.anchor}` | {change} | {move} | {note} |"
        )
    else:
        assert digest in lines[idx]
        if "X334" not in lines[idx]:
            fields = lines[idx].split(" | ")
            assert len(fields) == 6
            fields[3] += ". " + change
            fields[4] += ". " + move
            fields[5] = fields[5].removesuffix(" |") + ". " + note + " |"
            lines[idx] = " | ".join(fields)
    if loc is None:
        doc[start + 1 : start + 1] = [
            "",
            "**Recorded before** [X334](../../../tests/canonical/recorded-before.md). " + msg,
            "",
        ]
    else:
        stop = loc + 1
        while stop < end and doc[stop].strip():
            stop += 1
        if "X334" not in " ".join(doc[loc:stop]):
            doc.insert(stop, msg)
    page.write_text("\n".join(doc) + "\n", encoding="utf8", newline="\n")
    LEDGER.write_text("\n".join(lines) + "\n", encoding="utf8", newline="\n")
    log.append(dict(study=slug, manifest=key, page=page.as_posix(), reading=status, sha256=digest))
    pd.DataFrame(log).to_csv(out / "ledger.csv", index=False, lineterminator="\n")
