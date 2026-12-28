"""Check the exact targets behind point labels."""

from dataclasses import replace
from collections import Counter
import pytest
from tests import point_targets as point
from tests.unit.test_support_scope_sources import artifact
from tests.unit.test_measured_target_inventory import POINT_SCORED
from cleverly._support import registered_rows


@pytest.fixture(scope="module")
def inventory():
    rows = [r for r in registered_rows() if r.key.kind == "point"]
    mapped = {
        (slug, check): name for name, entries in POINT_SCORED.items() for slug, check, _ in entries
    }
    scores = list(point.scored(artifact, POINT_SCORED))
    passed = [s for s in scores if s.passed and s.scenario is None]
    placements = list(
        point.placed(
            [s for s in scores if s.passed and (s.slug, s.cell) not in point.UNLICENSED],
            rows,
            mapped,
        )
    )
    return rows, passed, placements


def _verify(rows, passed, placements, exceptions):
    scores = Counter((s.slug, s.cell) for s in passed)
    assert all(count == 1 for count in scores.values())
    covered = Counter((s.slug, s.cell) for s, _ in placements if s.scenario is None)
    assert scores == covered + Counter(exceptions.keys()), "missing or duplicate pass"
    assert exceptions.keys() <= scores.keys() and all(exceptions.values())
    by_id = {row.id: row for row in rows}
    for s, name in placements:
        assert s.passed and s.slug in by_id[name].evidence
    for s, name in placements:
        if s.scenario is None:
            assert point.interval(s.slug, s.cell) == s.interval, (s.slug, s.cell, s.interval)
    point.check_citations(rows, placements)
    assert point.differences(rows, placements) == KNOWN


def test_point_placements(inventory):
    _verify(*inventory, point.UNLICENSED)


@pytest.mark.parametrize(
    "plant",
    [
        "T52-P4",
        "T55-ATT",
        "T35-pooled",
        "PAR-to-PAF",
        "bootstrap-Wald",
        "dropped",
        "duplicate",
        "stale",
        "new-pass",
    ],
)
def test_point_inventory_rejects(inventory, plant):
    original, passed, placed = inventory
    rows = {r.id: r for r in original}
    exceptions = dict(point.UNLICENSED)
    passed = list(passed)
    placed = list(placed)
    if plant == "T52-P4":
        r = rows["T52.scaled_var.one_step.binary"]
        rows[r.id] = replace(r, key=replace(r.key, family=r.key.family | {"P4"}))
        match = "T52"
    elif plant == "T55-ATT":
        r = rows["T55.stacked"]
        rows[r.id] = replace(
            r,
            cells=tuple(
                c.replace("atc_known_score_stacked", "att_known_score_in_sample") for c in r.cells
            ),
        )
        match = "T55"
    elif plant == "stale":
        exceptions["two-phase-tmle", "interval_calibration/no_such_arm"] = "comparison"
        match = "missing or duplicate"
    elif plant == "new-pass":
        passed.append(replace(passed[0], cell="interval_calibration/new_arm"))
        match = "missing or duplicate"
    elif plant in {"duplicate", "dropped"}:
        i = next(i for i, (s, _) in enumerate(placed) if not s.scenario)
        if plant == "duplicate":
            placed.append(placed[i])
        else:
            placed.pop(i)
        match = "missing or duplicate"
    else:
        match = {
            "T35-pooled": "point_stratified_t_a_v1",
            "PAR-to-PAF": "v0_par",
            "bootstrap-Wald": "boot_ate_point_tmle",
        }[plant]
        (i,) = [
            i
            for i, (s, _) in enumerate(placed)
            if s.cell.startswith("interval_calibration/" + match + "__")
        ]
        s, row = placed[i]
        change = {
            "T35-pooled": {"target": s.target.split("[V=")[0]},
            "PAR-to-PAF": {"target": s.target.replace("par", "paf")},
            "bootstrap-Wald": {"interval": "wald"},
        }[plant]
        changed = replace(s, **change)
        assert changed != s
        placed[i] = changed, row
    with pytest.raises(AssertionError, match=match):
        _verify(list(rows.values()), passed, placed, exceptions)


# Each difference is reported for separate review. Coverage and SE ratio belong
# to the named cell alone.
KNOWN = {
    "T52.scaled_var.one_step.binary": (
        "binary_sv_one_step__widened",
        0.9545,
        1.0058,
        frozenset({"ey0"}),
    ),
    "T13": (
        "v0_par__correctly_specified",
        0.9492,
        0.9810,
        frozenset(
            {
                "ate",
                "att",
                "atc",
                "par",
                "ey[0]",
                "ey[1]",
                *(f"paf{v}" for v in ("", "[V=0]", "[V=1]", "[V=2]")),
            }
        ),
    ),
    "T14": (
        "v0_ate_crossfit__correctly_specified",
        0.9546,
        0.9940,
        frozenset(
            {"ate", *(f"ey[{a}]{v}" for a in (0, 1) for v in ("", "[V=0]", "[V=1]", "[V=2]"))}
        ),
    ),
    "T35.strata": (
        "point_stratified_t_a_v1__correctly_specified",
        0.9489,
        0.9984,
        frozenset(
            {
                f"{t}{v}"
                for t in (
                    "ey_ipsi[natural course]",
                    "ey_ipsi[T_a]",
                    "ey_ipsi[T_b]",
                    "ate_ipsi[T_a vs natural course]",
                    "ate_ipsi[T_b vs natural course]",
                )
                for v in ("", "[V=0.0]", "[V=1.0]")
                if not (t.startswith("ate_ipsi[T_a") and v == "[V=1.0]")
            }
        ),
    ),
}
