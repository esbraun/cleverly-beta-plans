"""Verify or insert the ledger entries for the six studies. Never edit a manifest."""

from hashlib import sha256
import json
from pathlib import Path
import sys

canonical = Path("tests/canonical")
ledger = canonical / "provenance-revisions.md"
text = ledger.read_text(encoding="utf-8")
anchor = "| study | source | recorded | current | judgement |\n| --- | --- | --- | --- | --- |\n"
assert text.count(anchor) == 1
entries = []
sources = set()
for study in (
    "learned_rule_in_sample",
    "learned_rule_strata",
    "learned_rule_optimal_value",
    "learned_rule_ovb_limits",
    "sdr_repeated",
    "thin_node_supplement",
):
    manifest = json.loads((canonical / study / "manifest.json").read_bytes())
    names = [study + "_properties"]
    if study.startswith("learned"):
        names.extend([study, "_" + study.removesuffix("_value") + "_law", "_learned_rule_law"])
    else:
        names.extend(["canonical_" + study, "canonical_ltmle"])
        if study == "thin_node_supplement":
            names.append(study)
    for name in names:
        source = "tests/studies/" + name + ".py"
        sources.add(source)
        recorded = manifest["study_module_sha256"][source]
        current = sha256(Path(source).read_bytes()).hexdigest()
        if name.endswith("_properties"):
            why = "The count and diagnostic readings use new draw flags. Recomputing the committed cells preserves both verdict columns."
        elif name in ("_learned_rule_law", "canonical_ltmle"):
            why = "Only callers opting into the new reader distinguish a withheld interval from a shown one. The recorded fits and limits stay as written."
        elif name == "thin_node_supplement":
            why = "The new miss requires a constant status with a retained spread. The committed gate readings do not change."
        elif name.startswith("_"):
            why = "A finite diagnostic spread passes the guard for two constant statuses where the old reader stopped. Shown estimates retain their inference."
        else:
            why = "The primary reader keeps the point and spread when a constant level withholds limits. It preserves every published truth-test verdict."
        reason = "result-neutral for the X385 reading of the committed rows only. " + why
        entries.append(
            f"| `{manifest['slug']}` | `{source}` | `{recorded}` | `{current}` | {reason} |"
        )
block = "\n".join(entries) + "\n"
if "--insert" in sys.argv:
    assert "result-neutral for the X385 reading" not in text
    ledger.write_text(text.replace(anchor, anchor + block), encoding="utf-8", newline="\n")
assert block in ledger.read_text(encoding="utf-8")
print(len(entries), "ledger entries verified for", len(sources), "sources")
