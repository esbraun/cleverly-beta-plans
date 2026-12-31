"""Read declaration metadata on BASE only. No masks, draws or fits."""

from pathlib import Path
import csv
import cleverly
from tests.studies import learned_regimen_fold_covariance as lc
from tests.studies import thin_node_supplement_properties as th
from tests.studies import five_fold_cvtmle_properties as cv

root = Path(cleverly.__file__).resolve().parents[2]
assert Path(lc.__file__).resolve().is_relative_to(root)
print(root.name + "/src/cleverly/__init__.py")
here = Path(__file__).resolve().parent
fields = next(csv.reader((here.parent / "replay_gates.csv").open(encoding="utf8")))
with (here / "additions.csv").open("w", newline="", encoding="utf8") as file:
    writer = csv.DictWriter(file, fields, lineterminator="\n")
    writer.writeheader()

    def emit(slug, gate, reader, state, **fields):
        row = dict(
            study=slug,
            gate=gate,
            reader="tests/studies/" + reader + ".py",
            state=state,
            **fields,
        )
        if state == "wait":
            row["class"] = "B"
        writer.writerow(row)

    emit(
        "five-fold-cvtmle",
        "scope",
        "five_fold_cvtmle_properties",
        "outside",
        note="Static targets including the default band " + str(cv.BAND_ESTIMANDS),
    )
    emit(
        "two_fold",
        "scope",
        "two_fold",
        "outside",
        note="No separate registered study. Round 1 and 2 sizing.",
    )
    for family, names in lc.STUDY.property_cells.items():
        for name in names:
            gates = ["missing", "fallback"]
            if family == "limits":
                gates = ["report"]
            elif family == "controls":
                gates += ["coverage" if name == "N1" else "se ratio"]
            else:
                gates += ["coverage"]
                if name != "U8":
                    gates += ["se ratio"]
                if family == "primary":
                    gates += ["bias"]
            for gate in gates:
                emit(
                    "learned-regimen-fold-covariance",
                    gate,
                    "learned_regimen_fold_covariance_properties",
                    "wait",
                    family=family,
                    cell=name,
                    draws=lc.CELLS[name].draws,
                    rule="PROPERTY_RULES",
                    stream="property",
                )
    for gate in ("coverage", "se ratio", "insufficient intervals"):
        emit(
            "learned-regimen-fold-covariance",
            gate,
            "learned_regimen_fold_covariance",
            "wait",
            family="primary",
            cell="primary",
            stream="study",
            draws=lc.PRIMARY_REPLICATES,
        )
    for name in th.study.PROPERTY_CELLS[th.study.FAMILY]:
        cell, h, arm = th._parts(name)
        if cell.share is None:
            continue
        for gate in th.gates_of(name) or ["report"]:
            emit(
                "thin-node-supplement",
                gate,
                "thin_node_supplement_properties",
                "wait",
                family=th.study.FAMILY,
                cell=name,
                role=th._role(name),
                draws=cell.replicates,
                stream="property",
                rule="read_gate",
                note="Status reads all rule horizons. Keep the paired controls.",
            )
from collections import Counter

print(
    Counter(
        (r["study"], r["state"])
        for r in csv.DictReader((here / "additions.csv").open())
    )
)
