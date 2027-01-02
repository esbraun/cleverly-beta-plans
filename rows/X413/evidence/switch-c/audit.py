import json
import re
from datetime import datetime
from difflib import SequenceMatcher
from pathlib import Path

pattern = re.compile(
    r"(?i)experimental|supported|support_(?:reason|evidence|limits|label)|OutcomeTailWarning|support (?:column|label)|(?:band|bootstrap|adjusted|simultaneous|pooled|fold_evaluated)_support|\.support\.(?:label|reason|row)|\b(?:low_dose_support|few_cluster|sparse_arm|estimated_weight)_plugin"
)
dest = Path(__file__).parent


def brief(l):
    return re.sub(r"\s+", " ", l.strip())[:78]


with (
    (dest / "hits.txt").open("w") as hits,
    (dest / "locations.txt").open("w") as changes,
    (dest / "rerun.txt").open("w") as rerun,
):
    for p in sorted(
        [
            *Path("tmle/docs/examples").rglob("*.ipynb"),
            *Path("tmle/docs/examples").rglob("*.md"),
            Path("tmle/docs/development/example-notebooks.md"),
            *Path("tmle/tests/unit/tutorial_semantics").glob("*.py"),
        ]
    ):
        name = p.relative_to("tmle")
        raw = p.read_text()
        old = (Path("base") / name).read_text()
        lines = raw.splitlines()
        if raw != old:
            diff = [
                b + 1
                for op, a, z, b, y in SequenceMatcher(
                    None, old.splitlines(), lines, autojunk=False
                ).get_opcodes()
                if op != "equal"
            ]
            print(name, ",".join(map(str, diff)), file=changes)
        stored = False
        if p.suffix == ".ipynb":
            cells = json.loads(raw)["cells"]
            times = [
                c["metadata"]["execution"] for c in cells if c["cell_type"] == "code"
            ]
            elapsed = (
                datetime.fromisoformat(times[-1]["iopub.status.idle"])
                - datetime.fromisoformat(times[0]["iopub.status.busy"])
            ).total_seconds()
            outputs = [
                i
                for i, l in enumerate(lines, 1)
                if l.startswith('   "outputs": [') and not l.endswith("[],")
            ]
            assert len(outputs) == sum(bool(c.get("outputs")) for c in cells)
            print(f"{p.stem} {elapsed:.1f}s", ",".join(map(str, outputs)), file=rerun)
            print(
                "python scripts/execute_notebook.py",
                name,
                "--timeout 7200" if "twins" in p.stem else "",
                file=rerun,
            )
        for i, l in enumerate(lines, 1):
            if l.startswith('   "outputs": ['):
                stored = True
            if l.startswith('   "source": ['):
                stored = False
            if not pattern.search(l):
                continue
            if stored:
                reason = "frozen output pending execution"
            elif "unsupported" in l:
                reason = "overlap count outside observed range"
            elif p.suffix == ".ipynb":
                reason = "learned value theory gap"
            elif (
                "_label:" in l
                or "168 of 400" in l
                or "sweep recorded" in l
                or '_label"]' in l
                or '_label"' in l
                or "every fit, before" in l
            ):
                reason = "historical study record"
            elif (
                "cautions" in l
                or "learned rules" in l
                or "bootstrap interval experimental" in l
            ):
                reason = "theory gap"
            else:
                reason = "internal classifier or raw status, plan 3.5 and 4.10"
            print(f"{name}:{i} {reason} | {brief(l)}", file=hits)
