"""From workspace root. Read committed summary and property rows, no regeneration."""

import csv
import re
import subprocess
import time
from collections import Counter
from pathlib import Path

from tests.studies.evidence.registry import registered

root = Path("tmle").resolve()


def git(*args):
    return subprocess.check_output(["git", "-C", "tmle", *args], text=True).strip()


assert git("rev-parse", "HEAD") == "7b178eda024dfbb2a49cdd3ddca4a5ffae43e473"
tracked = {k[2:]: k[0] for k in git("ls-files", "-t", "tests/canonical").splitlines()}
assert not git("diff", "HEAD", "--", "tests/studies")
start = time.process_time()
allrows = Counter()
studies = registered()
print(
    "slug summary properties direct_CIF candidates V_apart possible_moves missing_tables"
)
for study in studies:
    loc = study.artifacts.relative_to(root).as_posix()
    c = Counter()
    for file in ("summary.csv", "properties.csv"):
        key = loc + "/" + file
        if key not in tracked or tracked[key] == "S":
            continue
        with open(root / key, encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                c[file] += 1
                fields = " ".join(
                    str(v)
                    for k, v in row.items()
                    if k
                    in (
                        "scenario",
                        "estimand",
                        "property",
                        "cell",
                        "target",
                        "parameter",
                    )
                )
                if "cif_regimen[" in fields:
                    c["cif"] += 1
                if re.search(
                    "incidence_total|rmst|rmtl|total_incidence|sum_cause|cause_sum|V_apart",
                    fields,
                    re.I,
                ):
                    c["candidate"] += 1
                    c["apart"] += int("V_apart" in fields)
    missed = [
        f.split("/")[-1]
        for f, t in tracked.items()
        if t == "S" and f.startswith(loc + "/")
    ]
    # Resolve candidate targets by their actual constructions, see plan section 5.
    if c["candidate"]:
        if study.slug == "working-model-few-events":
            assert c["apart"] == c["candidate"]
            source = (
                root / "tests/studies/working_model_few_events_law.py"
            ).read_text()
            assert "gradient=lambda value: np.array([1.0, -1.0])" in source
            c["identity_review"] += c["apart"]
        elif study.slug in (
            "point-treatment-survival",
            "full-refit-bootstrap-and-derived-contrasts",
            "continuous-survival-functionals",
        ):
            c["other_engine_or_one_event"] += c["candidate"]
    c["possible_moves"] = c["candidate"] - c["other_engine_or_one_event"]
    c["possible_studies"] = int(c["possible_moves"] > 0)
    c["studies"] = 1
    c["has_rows"] = int(bool(c["summary.csv"] + c["properties.csv"]))
    c["candidate_studies"] = int(c["candidate"] > 0)
    c["sparse"] = int(bool(missed))
    allrows.update(c)
    print(
        study.slug,
        c["summary.csv"],
        c["properties.csv"],
        c["cif"],
        c["candidate"],
        c["apart"],
        c["possible_moves"],
        ",".join(missed) or "-",
    )
print("total", dict(allrows), "cpu", time.process_time() - start)
