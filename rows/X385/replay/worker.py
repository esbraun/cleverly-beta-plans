"""Single interpreter, one status policy. Intercept registered loops before dispatch."""

import json
import sys
import time
import warnings
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

import inject

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1] / "evidence-review/withheld-draws")
)
import withheld


@contextmanager
def seeds():
    # Also catch draws whose key carries a stream label instead of a seed.
    from unittest.mock import patch

    import numpy as np

    seen = []
    old = np.random.default_rng

    def rng(seed=None, *args, **kw):
        if isinstance(seed, (int, np.integer)):
            seen.append(int(seed))
        return old(seed, *args, **kw)

    with patch.object(np.random, "default_rng", rng):
        yield seen


def convert(x):
    import numpy as np

    if isinstance(x, np.generic):
        return x.item()
    if isinstance(x, np.ndarray):
        return x.tolist()
    raise TypeError(type(x).__name__)


def stable(key):
    if isinstance(key, (list, tuple)):
        return [stable(x) for x in key]
    if isinstance(key, (str, int, float, bool, type(None))):
        return key
    return getattr(key, "slug", getattr(key, "name", type(key).__name__))


def run(slug, start, end, on, db, smoke=False, tick=lambda: None):
    import pandas as pd
    from tests.studies.evidence import simultaneous as S

    import bands
    import masks
    import streams

    count = 0
    selected = set()
    for i, primary, key, seed, loop, rows in streams.binding(slug, start, end):
        known = slug == "thin-node-supplement" or any(
            r["state"] == "closed" for r in rows
        )
        if smoke:
            if slug == "default-simultaneous-bands" and not (
                known and i == 1082 and "survival" in rows[0]["cell"]
            ):
                continue
            if slug == "longitudinal-repeated-sdr" and (
                i not in (8, 94) or rows[0]["family"] != "correction_necessity"
            ):
                continue
            if slug == "learned-rule-fold-covariance":
                if i != 23 or not primary or rows[0]["family"] != "exceptional":
                    continue
            elif slug not in (
                "default-simultaneous-bands",
                "longitudinal-repeated-sdr",
            ):
                if i >= 2 or (primary, i) in selected:
                    continue
                selected.add((primary, i))
        tick()
        count += 1
        identity = json.dumps(
            [slug, primary, i, sorted({(r["family"], r["cell"]) for r in rows})]
        )
        saved = db.execute("select data from draws where id=?", (identity,)).fetchone()
        if saved and json.loads(saved[0]).get("stop"):
            raise RuntimeError(json.loads(saved[0])["stop"])
        if saved and (
            on or not json.loads(saved[0])["pair"] or json.loads(saved[0]).get("off")
        ):
            continue
        if not on and not saved:
            raise RuntimeError("incomplete screen")
        record = (
            json.loads(saved[0])
            if saved
            else {
                "index": i,
                "study": slug,
                "primary": primary,
                "seed": seed,
                "key": stable(key),
                "known": known,
                "streams": sorted({r["stream"] for r in rows}),
                "outputs": [] if primary else streams.outputs(loop, key),
                "classes": sorted({r["class"] for r in rows}),
            }
        )
        t = time.process_time()
        inject.availability.clear()
        inject.flags.clear()
        inject.reads.clear()
        bands.observations.clear()
        if on and count == 1:
            for name, module in list(sys.modules.items()):
                if (
                    name.startswith("tests.studies.")
                    and vars(module).get("joint_coverage_rows") is bands.original
                ):
                    module.joint_coverage_rows = bands.joint
        side = {}
        fitting = mask = False
        try:
            with seeds() as seen, warnings.catch_warnings():
                warnings.simplefilter("ignore")
                x = loop["draw"](key) if loop["draw"] else None
                side["sample_seeds"] = seen.copy()
                mask = known and masks.flag(slug, key, x, rows)
                if not known or mask or smoke:
                    fitting = True
                    fitted = loop["fit_one"](key, x)
                    fitting = False
                    pos = loop["rows_at"]
                    values = fitted if pos is None else fitted[pos]
                    if isinstance(values, pd.DataFrame):
                        values = values.to_dict("records")
                    if isinstance(values, dict):
                        values = [values]
                    side["rows"] = list(values)
                    if not side["rows"] or not all(
                        isinstance(row, dict) for row in side["rows"]
                    ):
                        raise ValueError("invalid row shape")
                side.update(
                    seeds=seen,
                    availability=dict(Counter(str(v) for v in inject.availability)),
                    hits=sorted(set(inject.flags)),
                    bands=list(bands.observations),
                )
                if "A" in record["classes"]:
                    side["reads"] = [list(r) for r in inject.reads]
                if on:
                    record["flag"] = bool(mask or inject.flags or bands.observations)
                    record["pair"] = record["flag"] or smoke
                else:
                    if "failure" in record["on"]:
                        raise AssertionError("failure changed")
                    if "earlier" in record["on"]:
                        raise AssertionError("earlier refusal changed")
                    a, b = side["rows"], record["on"]["rows"]
                    if side["sample_seeds"] != record["on"]["sample_seeds"]:
                        raise AssertionError("random streams changed")
                    if "withheld" not in record["on"]:
                        if "A" in record["classes"] and json.dumps(
                            a, default=convert, sort_keys=True
                        ) != json.dumps(b, sort_keys=True):
                            limits = (
                                record["flag"]
                                and not record["on"]["bands"]
                                and not side["bands"]
                                and all(r["family"] != S.FAMILY for r in rows)
                                and all(f != S.FAMILY for f, _ in record["outputs"])
                                and all(r.get("property") != S.FAMILY for r in a + b)
                                and withheld.moved(
                                    slug,
                                    json.loads(json.dumps(a, default=convert)),
                                    b,
                                    side["reads"],
                                    record["on"]["reads"],
                                )
                            )
                            if not limits:
                                raise AssertionError("Class A rows differ")
                            # The study wrote a withheld interval's diagnostic limits.
                            # Read the draw as one its reader refused.
                            record["on"].update(
                                withheld={
                                    "name": next(iter(limits)),
                                    "status": next(iter(limits.values())),
                                },
                                moved=limits,
                                diagnostic_rows=b,
                                rows=[],
                            )
                        if any(row.get("property") == S.FAMILY for row in a + b):
                            bands.controls(a, b)
                        record["changed"] = json.dumps(
                            a, default=convert, sort_keys=True
                        ) != json.dumps(b, sort_keys=True)
        except Exception as exc:  # noqa: BLE001 - record the study error
            from tests.studies.evidence.replication import recordable

            failure = type(exc).__name__ + " " + str(exc)
            held = withheld.refused(exc) if on and fitting else None
            older = withheld.earlier(slug, exc) if fitting else None
            if (
                held
                and (mask or inject.flags)
                and not bands.observations
                and all(r["family"] != S.FAMILY for r in rows)
                and all(family != S.FAMILY for family, _ in record["outputs"])
            ):
                side.update(
                    withheld={"name": held[0], "status": held[1]},
                    seeds=seen,
                    rows=[],
                    bands=[],
                    hits=sorted(set(inject.flags)),
                )
                record["flag"] = record["pair"] = True
            elif (
                older
                and not bands.observations
                and all(r["family"] != S.FAMILY for r in rows)
                and all(family != S.FAMILY for family, _ in record["outputs"])
                and (
                    on
                    or (older, side["sample_seeds"])
                    == (record["on"].get("earlier"), record["on"]["sample_seeds"])
                )
            ):
                # The interval is hidden without the rule too, so the draw is a loss only
                # when the rule flags another part of it.
                side.update(
                    earlier=older,
                    seeds=seen,
                    rows=[],
                    bands=[],
                    hits=sorted(set(inject.flags)),
                )
                if on:
                    record["flag"] = bool(mask or inject.flags)
                    record["pair"] = True
            elif not on and ("withheld" in record["on"] or "earlier" in record["on"]):
                record["stop"] = failure
            elif not isinstance(exc, AssertionError) and recordable(exc):
                side.update(
                    failure=failure,
                    seeds=seen,
                    rows=[],
                    bands=[],
                    hits=sorted(set(inject.flags)),
                )
                record["flag"] = record["pair"] = True
                if not on and failure != record["on"].get("failure"):
                    record["stop"] = "failure changed: " + failure
            else:
                record["stop"] = failure
                record["pair"] = False
        side["cpu"] = time.process_time() - t
        record["on" if on else "off"] = side
        db.execute(
            "insert or replace into draws values(?,?)",
            (identity, json.dumps(record, default=convert)),
        )
        db.commit()
        if "stop" in record:
            raise RuntimeError((identity, record["stop"]))
    actual = db.execute(
        "select count(*) from draws where id like ?", ('["' + slug + '",%',)
    ).fetchone()[0]
    if actual != count or not count:
        raise RuntimeError((slug, actual, count))
    print(slug, "on" if on else "off", count, round(time.process_time(), 2), flush=True)
    return count
