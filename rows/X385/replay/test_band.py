"""Run as a script with frozen BASE first on PYTHONPATH."""

import math

import inject


def reject(f, *a):
    try:
        f(*a)
    except (ValueError, AssertionError) as ex:
        print("expected stop", ex)
    else:
        raise AssertionError("did not stop")


def main():
    inject.install()
    import cleverly

    print(cleverly.__file__)
    from tests.studies import default_band_properties as b
    from tests.studies.evidence import simultaneous as S

    import bands

    inject.observe(True)
    key = next(k for k in b._payloads() if k[0][:2] == ("survival_crossfit", 1082))
    assert key[0][-1] == 2143463966
    from dataclasses import replace

    capture = []

    def reader(result, truth, names, **kw):
        capture.append((result, truth, names, kw))
        return bands.joint(result, truth, names, **kw)

    b.joint_coverage_rows = reader
    rows = b._fit_replication(key, b._draw(key))
    (obs,) = bands.observations
    print(obs, rows, inject.flags)
    assert len(obs["missing"]) == 2 and obs["remaining"] == 8 and obs["covers"]
    assert math.isclose(obs["critical"], 2.584002174849096, abs_tol=1e-12)
    assert math.isclose(obs["partial"], 2.5585566248581326, abs_tol=1e-12)
    assert math.isclose(rows[1]["estimate"], 1.8999887368317252, abs_tol=1e-12)
    assert [r["covered"] for r in rows] == [0, 1]
    result, truth, names, kw = capture[0]
    one = next(n for n in names if n not in obs["missing"])
    values = {
        n: v if n == one else replace(v, inference=bands.STATUS)
        for n, v in result.estimates.items()
    }
    unbuilt = replace(result, estimates=values, simultaneous=None)
    missed = bands.joint(unbuilt, truth, names, **kw)
    assert missed == rows and bands.observations[-1]["remaining"] == 1
    print("one member, unbuilt, miss with identical control")
    status = {"a": bands.STATUS, "b": "influence_curve"}
    reject(bands.members, list(status), status, {"a"})
    assert bands.members(list(status), status, None) == ["a"]
    status["c"] = "influence_curve"
    reject(bands.members, list(status), status, None)
    for cell in (S.CONTROL, S.SCALE_CONTROL, "normal_reference"):
        row = dict(rows[1], cell=cell)
        reject(bands.controls, [row], [dict(row, covered=0)])
    reject(bands.readings, 2400, 2332, [True, True])
    print(bands.readings(2400, 2262, [True, True]))
    print("PASS")


if __name__ == "__main__":
    main()
