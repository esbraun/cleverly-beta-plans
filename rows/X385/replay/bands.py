"""Only the positive band row can take the incomplete-family miss."""

from unittest.mock import patch
from tests.studies.evidence import simultaneous as S
from scipy.stats import beta

original = S.joint_coverage_rows
observations = []
STATUS = "constant_node_plugin"


def members(names, status, built):
    expected = set(names)
    missing = {n for n in names if status[n] == STATUS}
    kept = expected - missing
    if (
        len(expected) != len(names)
        or not missing
        or (built is None and len(kept) >= 2)
        or (built is not None and set(built) != kept)
    ):
        raise AssertionError(
            f"unexpected band members {built}, expected {sorted(kept)}"
        )
    return sorted(missing)


def joint(result, truth, names, **kw):
    result = S.plugin_family(result, names)
    status = {n: result[n].inference for n in names}
    if STATUS not in status.values():
        return original(result, truth, names, **kw)
    band = result.simultaneous
    built = None if band is None else band.bands
    missing = members(names, status, built)
    # Rebuild from the very same curves, multiplier seed and configuration.
    with patch.object(S, "TRUNCATED", STATUS):
        full = S.plugin_family(result, names)
    rows = original(full, truth, names, **kw)
    critical = rows[0]["std_error"]
    point = S._pointwise_reading(
        {n: result[n] for n in names}, truth, kw["pointwise_critical"]
    )
    if point != (rows[1]["estimate"], bool(rows[1]["covered"])):
        raise AssertionError("pointwise control changed")
    rows[0].update(estimate=critical + S.REFUSED_MARGIN, covered=0, rejected=1)
    observations.append(
        dict(
            cell=rows[0]["cell"],
            replicate=kw["replicate"],
            missing=missing,
            remaining=len(names) - len(missing),
            critical=critical,
            partial=None if band is None else band.critical_value,
            covers=built is not None
            and all(lo <= truth[n] <= hi for n, (lo, hi) in built.items()),
        )
    )
    return rows


def controls(off, on):
    def select(rows):
        return [
            r
            for r in rows
            if "control" in str(r.get("role", ""))
            or "control" in r.get("cell", "")
            or "normal_reference" in r.get("cell", "")
        ]

    import json
    from worker import convert

    if json.dumps(select(off), sort_keys=True, default=convert) != json.dumps(
        select(on), sort_keys=True, default=convert
    ):
        raise AssertionError("STOP control rows changed")


def holds(hits, n):
    if not n:
        raise ValueError("STOP no complete bands")
    return bool(
        hits
        and hits < n
        and beta.ppf(0.005, hits, n - hits + 1) >= 0.92
        and beta.ppf(0.995, hits + 1, n - hits) <= 0.98
    )


def readings(total, complete_hits, partial, gate=holds):
    n = total - len(partial)
    miss = gate(complete_hits, total)
    omit = gate(complete_hits, n)
    result = dict(
        miss=miss,
        omit=omit,
        incomplete=len(partial),
        complete_coverage=complete_hits / n,
        remaining_coverage=sum(partial) / len(partial) if partial else None,
    )
    if miss != omit:
        raise ValueError(f"STOP one reading only {result}")
    if not miss:
        raise ValueError(f"STOP gate lost {result}")
    return result
