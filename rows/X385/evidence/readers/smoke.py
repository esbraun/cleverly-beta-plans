"""Render the smoke cells here because the evidence page renderer is shared."""

from pathlib import Path
import cleverly
import pandas as pd
from tests.studies import learned_rule_in_sample_properties as tree
from tests.studies import learned_rule_strata_properties as strata
from tests.studies import learned_rule_ovb_limits_properties as limits
from tests.studies import learned_rule_optimal_value_properties as optimal
from tests.studies import canonical_thin_node_supplement as thin
from tests.studies import sdr_repeated_properties as sdr
from tests.studies.evidence import replication, property_failures
from tests.studies.fold_floor import few_folds_allowed

assert Path(cleverly.__file__).is_relative_to(Path.cwd() / "src")
out = [
    "# X385 smoke draws",
    "",
    "These counts describe test inputs. They do not estimate withholding rates for the registered runs.",
    "",
]


def table(name, rows):
    out.extend(
        ["## " + name, "", "| Cell | Draws | Withheld | Failed |", "| --- | ---: | ---: | ---: |"]
    )
    for cell, group in rows.groupby("cell"):
        held = group.withheld.fillna(0).eq(1)
        assert group.loc[held, "covered"].eq(0).all()
        assert replication.invalid_rows(group) is None
        lost = group["failed_replicates"].max() if "failed_replicates" in group else 0
        out.append(f"| `{cell}` | {len(group)} | {held.sum()} | {lost} |")
    out.append("")


with few_folds_allowed():
    for study, cap in [(tree, 2), (strata, 3)]:
        with replication.recording(study.STUDY.implementation) as collector:
            rows = study.generate_property_rows(
                n_jobs=1, record=tree.base.smoke_record(study.STUDY), cap=cap
            )
        assert property_failures.frame(collector) is None
        table(study.STUDY.slug, rows)
        if study is tree:
            summary = rows[["property", "cell"]].drop_duplicates().copy()
            tree.base.count_withheld(summary, rows)
            tree.report_interpolation(summary, rows)
            line = summary.loc[summary.cell.eq(tree.INTERPOLATING_CELL.split("/")[1])].iloc[0]
            out.extend(
                [
                    f"Interpolating control with {int(line.withheld_replicates)} withheld and {int(line.shown_replicates)} shown. There are {line.shown_reading}. The full gate compares the SE ratio upper limit with {study.STUDY.margins.calibration_se_ratio[0]}.",
                    "",
                ]
            )
    rows = []
    for scenario in sdr.SCENARIO_FOLDS:
        for i in range(2):
            for row in sdr.primary_pilot_task((scenario, i, 1000)):
                rows.append(dict(row, cell=scenario + "/" + row["label"]))
    table("longitudinal-repeated-sdr P1", pd.DataFrame(rows))
    key = next(key for key in limits._payloads(limits.STUDY, None) if key[0][1:3] == ("S4", 1010))
    table(
        "learned-rule-ovb-limits S4 draw 1010",
        pd.DataFrame(limits._replication(key, limits._draw(key))),
    )
    law = optimal.law
    fitted = law.measured(
        law.draw("wrong_limit", 600, 9983000),
        "wrong_limit",
        law.LEARNERS["wrong_limit"](),
        9983007,
        known_g=True,
    )
    table(
        "learned-rule-optimal-value",
        pd.DataFrame([optimal._row(optimal.TARGET_FAMILY, (0, 600, 1), fitted)]),
    )
    rows = []
    for i in (0, 1):
        frame, truth = thin.draw_scenario(thin.PRIMARY_SCENARIO, thin.design.N, i)
        rows.extend(thin.cleverly_rows(frame, truth, thin.PRIMARY_SCENARIO, i))
    table("thin-node-supplement primary", pd.DataFrame(rows).rename(columns={"estimand": "cell"}))
Path(__file__).with_name("smoke.md").write_text("\n".join(out), newline="\n")
print("Smoke tables verified")
