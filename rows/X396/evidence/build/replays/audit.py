from pathlib import Path
import cleverly
assert Path(cleverly.__file__).resolve().is_relative_to(Path("tmle/src").resolve())
import csv
import json
from pathlib import Path

import numpy as np

base = Path(__file__).parent


def rows(name):
    return list(map(json.loads, ((base.parents[2]/"probes" if name in ("support","retry","weighted") else base) / (name + ".txt")).read_text().splitlines()))


records = {r[0]: r for r in rows("support") + rows("retry") + rows("weighted")}
print(
    "support",
    len(records),
    [k for k, v in records.items() if not v[2].startswith("ok")],
)
for k, (_, _, fit, est) in records.items():
    for n, label, y, _, cluster, rec, scale, own, tr in est:
        if cluster or y != "binomial" or tr or own or rec == [True, True]:
            continue
        if label == "supported" or k.startswith("AI.known"):
            print("no record", k, n, label)
inventory = rows("inventory")
print(
    "registry",
    len(inventory),
    sum(i["rows"] for i in inventory),
    sum(bool(i["tags"]) for i in inventory),
)
for i in inventory:
    if i["tags"]:
        print(i["slug"], i["rows"], ",".join(i["tags"]))
replay = rows("replay")
moved = set()
for r in replay:
    for key, se, width, change, *_ in r["changes"]:
        if change:
            moved.add((r["study"], r["label"], key))
print("fit movement", len(set(a for a, b, c in moved)))
for study, label, key in sorted(moved):
    print(study, label, key)
pairs = rows("paired")
for label in sorted({r["label"] for r in pairs}):
    for index in (0, 1):
        x = np.array([r["changes"][index][1] for r in pairs if r["label"] == label])
        print(
            label,
            index,
            len(x),
            sum(x > 1.0001),
            sum(x > 1.05),
            np.round([x.mean(), np.quantile(x, 0.99), x.max()], 6),
        )
print("measured cpu seconds", sum(r["sec"] for r in pairs + replay))
from tests.studies.evidence.registry import registered

found = set()
for study in registered():
    for name in ("properties.csv", "summary.csv"):
        p = study.artifact(name)
        if not p.exists():
            continue
        with p.open(encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if name == "summary.csv":
                    k = (study.slug, row.get("scenario"), row.get("estimand"))
                    if k not in moved or row["implementation"] != study.implementation:
                        continue
                    cell = "/".join(k[1:])
                else:
                    cell = row.get("cell", "")
                    if row.get(
                        "property"
                    ) != "interval_calibration" or not cell.endswith(
                        "__correctly_specified"
                    ):
                        continue
                    if (
                        study.slug.startswith("adaptive-iptw")
                        and cell.startswith(("ate_d__", "ate_s__"))
                        and "known_regimes" in cell
                    ):
                        k = (
                            "pd_repeats_regimes"
                            if "_repeated" in cell
                            else "pd_regimes"
                        ) + ("_one_step" if "one_step" in cell else "")
                        if (
                            study.slug,
                            k,
                            f"ate_regime[{cell[4]} vs never]",
                        ) not in moved:
                            continue
                    elif (
                        study.slug == "longitudinal-repeated-crossfit"
                        and cell.startswith(("d_ltmle_dynamic", "d_sdr_dynamic"))
                    ):
                        if (
                            study.slug,
                            "calibration_d.law_d_" + cell.split("_")[1],
                            "ate_regimen[treat_if_l2 vs never]",
                        ) not in moved:
                            continue
                    else:
                        continue
                found.add(study.slug)
                print(
                    "match",
                    study.slug,
                    cell,
                    *[round(float(row[j]), 5) for j in ("se_ratio", "coverage")],
                )
print("matched studies", len(found), sorted(found))

from cleverly._support import registered_rows

candidates = {r["slug"] for r in inventory if r["tags"]}
extra = set()
with (base / "cells.txt").open("w", newline="\n") as out:
    for r in registered_rows():
        if "repeated" in r.key.splitting or r.id.startswith("AI."):
            extra.update(set(r.evidence) - candidates)
    print("additional references by support key", sorted(extra))
    candidates.update(extra)
    for s in registered():
        if s.slug not in candidates:
            continue
        print(s.slug, file=out)
        for r in registered_rows():
            if s.slug in r.evidence:
                print(" support", r.id, *r.cells, file=out)
        for name in (
            "summary.csv",
            "properties.csv",
            "performance-tests.csv",
            "equivalence.csv",
        ):
            p = s.artifact(name)
            if not p.exists():
                continue
            with p.open(encoding="utf-8-sig") as f:
                cells = {
                    tuple(
                        row.get(j, "")
                        for j in (
                            "scenario",
                            "estimand",
                            "property",
                            "cell",
                            "statistic",
                            "test",
                            "metric",
                            "name",
                        )
                    )
                    for row in csv.DictReader(f)
                }
            for cell in sorted(cells):
                print(" " + name, *[c for c in cell if c], file=out)
