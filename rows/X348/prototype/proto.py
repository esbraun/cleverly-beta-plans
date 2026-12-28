"""Point study targets, keyed by published checks."""

from __future__ import annotations
import math
from collections import Counter
from dataclasses import dataclass
from typing import Any

from cleverly._support import registered_rows
from tests.studies.evidence.registry import registered, StudyRecord
from tests.studies.support_cases import CASES

FAMILY = "interval_calibration"


@dataclass(frozen=True)
class Score:
    slug: str
    cell: str
    target: str
    interval: str
    passed: bool
    truth: float
    scenario: str | None = None


def _projection(slug, study):
    if slug == "conditional-projection":
        for group in study.GROUPS:
            if group.law == "assess":
                for name in study.assess_names():
                    yield f"{group.label}_{study.ASSESS_LABELS[name]}__{study.POSITIVE}", name
            elif group.calibration:
                for term in study.TERMS:
                    yield study.calibration_cell(group.label, term), f"{study.stem(group)}[{term}]"
    elif slug == "projection-compositions":
        for group in study.GROUPS:
            for arm in group.arms:
                for name in group.names():
                    yield study.calibration_cell(group, arm, name), name
    elif slug == "projection-methods":
        for group in study.GROUPS:
            for term in group.arms:
                yield study.calibration_cell(group, term), group.name(term)
    elif slug == "projection-evidence":
        for group in study.GROUPS:
            for arm in group.arms:
                for term in group.terms:
                    yield (
                        study.calibration_cell(group, arm, term),
                        group.name(term, study.arm_level(arm)),
                    )


def _adapter(study: StudyRecord, mod: Any, cell: str, truth: float) -> str:
    slug = study.slug
    label = cell.partition("__")[0]
    if slug in {
        "conditional-projection",
        "projection-methods",
        "projection-evidence",
        "projection-compositions",
    }:
        return dict(_projection(slug, mod.study))[cell]
    if slug in {"fold-evaluated-strata", "learned-rule-strata"}:
        return {
            f"{setting}_{tag}": mod.law.parameter(tag)
            for setting in mod.SETTING_LABELS
            for tag in mod.law.PARAMETER_LABELS
        }[label]
    if slug in {"learned-rule-contrast", "learned-rule-contrast-comparators"}:
        names = {
            f"{scenario}_{report}_{tag}": value
            for scenario in mod.LAW_FAMILY
            for report in mod.REPORTS
            for tag, value in mod.law.TAGS.items()
        }
        value = names[label]
        return value if isinstance(value, str) else value[1]
    if slug == "learned-rule-intermediate":
        which, level = label.split("_z")
        name = {"known": mod.law.KNOWN_ESTIMAND, "learned": mod.law.ESTIMAND}[which]
        return f"{name}[Z={level}]"
    if slug == "learned-rule-optimal-compositions":
        return {k: v for names in mod.law.PARAMETERS.values() for k, v in names.items()}[label]
    if slug == "point-shift-learned-density":
        tag = label.removeprefix(mod.study.GATED_ARM + "_")
        assert math.isclose(truth, mod.law.TRUTH[tag], abs_tol=1e-8)
        return mod.law.CONTRASTS[tag]
    if slug == "two-phase-tmle":
        return {
            mod._placement(arm, family)[1]: mod.law.ESTIMAND[family]
            for family in mod.law.FAMILIES
            for arm in mod.study.PRIMARY_ARMS
        }[cell]
    if slug.startswith("ctmle-oat-per-arm-parametric"):
        spec = next(
            c
            for group in mod.GROUPS.values()
            for c in mod.cells_of(group.name)
            if c.name == cell and c.family == FAMILY
        )
        assert math.isclose(mod.truth(spec.truth, spec.estimand), truth, abs_tol=1e-8)
        return mod._estimate_name(spec.estimand)
    if slug == "stacked-mar-arm-indexed-cvtmle":
        law = mod.laws.LAWS[label.split("_")[0]]
        return {mod.laws.label(law, n): n for n in mod.laws.ESTIMANDS[law.key]}[label]
    if slug == "canonical-tmle":
        return next(c.estimand for c in mod.cells() if c.property == FAMILY and c.cell == cell)
    if slug == "full-refit-bootstrap-and-derived-contrasts":
        # full_refit_bootstrap_properties._rows, line 332
        assert label == "boot_ate_point_tmle" and math.isclose(truth, mod.TRUTHS[label])
        return "ate"
    if slug == "canonical-drtmle":
        # drtmle_properties._fit_drawn indexes the ATE of the registered scenario.
        assert "ate" in study.estimands
        return "ate"
    if slug == "point-msm":
        return next(n for n in study.estimands if n == f"msm[{label}]")
    if slug == "case-control-known-prevalence":
        return next(n for n in study.estimands if label.endswith("_" + n.split(": ")[-1]))
    if slug in {"learned-rule-ep", "learned-rule-ep-declared"} and label.startswith("optimal"):
        return (mod.study if slug.endswith("declared") else mod.law).OPTIMAL_ESTIMAND
    if slug.startswith("learned-rule-"):
        (name,) = study.estimands
        return name
    if slug == "riesz-direct":
        return mod._CELL_DRAWS[cell][-1]
    if slug in {"known-treatment-mechanism", "riesz-point"}:
        return next(name for name in study.estimands if "_" + name + "_" in "_" + cell)
    if slug == "learned-weighted-tmle":
        return mod.TARGET_ATE
    return mod.TARGET


def _point(slug, name):
    if slug in {"categorical-incremental", "vector-mtp"}:
        return name.startswith("point_")
    if slug == "known-mechanism-sample-weights":
        return name == "SW" or name.startswith("sw_")
    if slug == "full-refit-bootstrap-and-derived-contrasts":
        return name.startswith("boot_ate_point_tmle__")
    return slug not in {
        "clustered-few-cluster-tmle",
        "default-simultaneous-bands",
        "band-t-reference",
    }


def scored(artifact, point_scored):
    mapped = {
        (slug, check): target
        for entries in point_scored.values()
        for slug, check, target in entries
    }
    cited = {slug for row in registered_rows() if row.key.kind == "point" for slug in row.evidence}
    for study in registered():
        slug = study.slug
        if slug not in cited:
            continue
        truths = {
            (r["implementation"], r["scenario"], r["estimand"]): float(r["truth"])
            for r in artifact(slug, "summary.csv")
        }
        for r in artifact(slug, "performance-tests.csv"):
            scenario = r["scenario"]
            if not r["implementation"].startswith("cleverly") or not _point(slug, scenario):
                continue
            name = r["estimand"]
            assert name in study.reported(r["implementation"])[scenario]
            if scenario in study.reported_scenarios:
                continue
            key = f"primary/{scenario}/{name}"
            yield Score(
                slug,
                key,
                mapped.get((slug, key), name),
                "point" if scenario in study.point_only_scenarios else "wald",
                r["passed"] == "True",
                truths[r["implementation"], scenario, name],
                scenario,
            )
        selected = [
            r
            for r in artifact(slug, "properties.csv")
            if r["role"] == "positive" and r["property"] == FAMILY and _point(slug, r["cell"])
        ]
        if not selected:
            continue
        mod = study.properties()
        declared = {
            c.cell: c.estimand
            for c in getattr(mod, "declared_cells", lambda: [])()
            if c.property == FAMILY
        }
        for r in selected:
            cell = r["cell"]
            assert cell in study.property_cells[FAMILY]
            key = FAMILY + "/" + cell
            truth = float(r["truth"])
            name = (
                declared.get(cell) or mapped.get((slug, key)) or _adapter(study, mod, cell, truth)
            )
            interval = "percentile" if cell.startswith("boot_") or "__boot_" in cell else "wald"
            yield Score(slug, key, name, interval, r["passed"] == "True", truth)
