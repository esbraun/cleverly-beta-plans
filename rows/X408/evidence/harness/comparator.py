"""Preflight entire triples before streaming their rows in schedule order."""

import json
import math
import re
import sys
from base64 import b64decode
from collections import Counter
from contextlib import ExitStack
from itertools import combinations, product
from pathlib import Path

import numpy as np
from cleverly._inference_status import is_labelled, supplies_inference
from cleverly.inference.delta import reference_quantile, two_sided_pvalue
from expected import decide, name, records, sample, specs
from schedule import (
    METHODS,
    ROOT,
    RUNS,
    THREADS,
    b_seed,
    check_env,
    git,
    index_list,
    settings,
    write,
)


class InfrastructureError(Exception):
    pass


def unique(pairs):
    d = dict(pairs)
    assert len(d) == len(pairs)
    return d


def read(s):
    def invalid(value):
        raise AssertionError(value)

    return json.loads(s, object_pairs_hook=unique, parse_constant=invalid)


def preflight(triple):
    try:
        assert len(triple) == 3
        for item in triple:
            a = item["before"]
            assert a == item["after"] == triple[0]["before"]
            assert a["host"] and a["cpu"] and a["kernel"] and a["features"]
            assert a["python"].startswith("3.13.") and a["versions"]["numpy"] == "2.5.5"
            assert a["threads"] == dict.fromkeys(THREADS, "1")
            blas = [p for p in a["pools"] if p["user_api"] == "blas"]
            assert blas and all(p["num_threads"] == 1 for p in a["pools"])
            assert all(
                p["architecture"].lower() == a["kernel"].lower() and p["version"]
                for p in blas
            )
    except (AssertionError, KeyError, TypeError, AttributeError, IndexError) as exc:
        raise InfrastructureError(
            "unmatched host, dependencies, threads or BLAS kernel"
        ) from exc


def array(v):
    dtype, shape, encoded = v
    a = np.frombuffer(b64decode(encoded, validate=True), dtype=np.dtype(dtype)).reshape(
        shape
    )
    assert a.size and np.isfinite(a).all()
    return a


def validate(e, n):
    assert set(e) == set(
        "psi se variance curve status shown label support dfs rest display".split()
    )
    assert math.isfinite(e["psi"]) and math.isfinite(e["se"]) and e["se"] >= 0
    assert array(e["curve"]).shape == (n,) and array(e["variance"]).shape == ()
    assert set(e["dfs"]) == set(
        "reference_df small_sample_df deciding_df design_df stamped_df effective_df".split()
    )
    for key, value in e["dfs"].items():
        if value == "infinite":
            assert key in ("small_sample_df", "effective_df")
            assert e["dfs"]["small_sample_df"] == "infinite"
        else:
            assert value is None or math.isfinite(value)
    assert e["shown"] is supplies_inference(e["status"])
    d = e["display"]
    for key in ("reference_df", "effective_df"):
        if key in d or e["dfs"][key] == "infinite":
            assert d[key] is not None and d[key] == e["dfs"][key]
    assert ("inference" in d) == is_labelled(e["status"])
    if "inference" in d:
        assert d["inference"] == e["status"]
    assert d["psi"] == e["psi"] and d["support"] == e["label"] == e["support"]["label"]
    assert d["std_err" if e["shown"] else "plugin_std_err"] == e["se"]
    if e["shown"]:
        assert all(math.isfinite(d[k]) for k in ("ci_lower", "ci_upper"))
        if d["p_value"] == "NaN":
            assert e["se"] == 0 and d["ci_lower"] == d["ci_upper"] == e["psi"]
        else:
            assert math.isfinite(d["p_value"])
    else:
        assert d["inference"] == e["status"]
        assert not set(d) & {"ci_lower", "ci_upper", "std_err", "p_value"}
        for k in ("plugin_interval_lower", "plugin_interval_upper"):
            assert d[k] == "NaN" or math.isfinite(d[k])


def check_table(table, r, m, which):
    fields = table["fields"]
    assert len(fields) == len(set(fields))
    keys = list(product((m["label"], "ctl"), range(1, m["K"] + 1)))
    assert len(table["rows"]) == len(keys)
    estimates = [r["functions"][f"table/{p}/{h}"][which] for p, h in keys]
    flagged = any(not e["shown"] for e in estimates)
    public = any(e["shown"] for e in estimates) or supplies_inference(r["fit_status"])
    required = {"regimen", "time", "total", "support", "excess"}
    if public:
        required.add("std_err")
    if flagged:
        required.add("plugin_std_err")
    if flagged or any(is_labelled(e["status"]) for e in estimates):
        required.add("inference")
    assert set(fields) == required, (fields, required)
    for values, key, e in zip(table["rows"], keys, estimates, strict=True):
        row = dict(zip(fields, values, strict=True))
        assert (row["regimen"], row["time"]) == key
        assert row["support"] == e["label"] and row["total"] == e["psi"]
        assert row["excess"] == max(0.0, e["psi"] - 1.0)
        if "inference" in fields:
            assert row["inference"] == e["status"]
        else:
            assert (
                not flagged
                and not is_labelled(r["fit_status"])
                and r["fit_status"] == e["status"]
            )
        if public:
            assert row["std_err"] == (e["se"] if e["shown"] else None)
        if flagged:
            assert row["plugin_std_err"] == (None if e["shown"] else e["se"])


def check_fit(r, m, any_event, build):
    assert set(r) == set(
        "converged fit_status labelled hooks plans treatment weights estimates functions carried records tables".split()
    )
    assert type(r["converged"]) is bool and r["labelled"] == is_labelled(
        r["fit_status"]
    )
    lab = m["label"]
    assert list(r["plans"]) == [lab, "ctl"]
    base = records(m, any_event)
    assert list(r["estimates"]) == list(r["carried"]) == list(base)
    assert len(base) == 3 * m["K"] * (1 if any_event else len(m["cs"]))
    for e in r["estimates"].values():
        validate(e, m["n"])
    if not any_event:
        for p, path in m["paths"].items():
            if path["paid"]:
                for c in {j for j, _ in path["seen"]}:
                    assert r["carried"][name(p, c, m["K"])]
    assert len(r["hooks"]) == int(build)
    if build:
        (hook,) = r["hooks"]
        assert hook["before"] == hook["after"] and re.fullmatch(
            "[a-f0-9]{64}", hook["before"]
        )
        want = {k: [] for k in base}
        if not any_event and any(p["full"] for p in m["paths"].values()):
            for k, parts in base.items():
                for part in parts:
                    p = part[0]
                    path = m["paths"][p]
                    want[k].append(
                        [
                            *part,
                            dict(
                                label=p,
                                horizon=m["K"],
                                seen=path["seen"],
                                survivor=path["survivor"],
                                full=path["full"],
                                supplemented=path["paid"],
                            ),
                        ]
                    )
        assert hook["records"] == want and r["records"] == [want, want]
    else:
        assert r["records"] == []
    target = m["paths"][lab]
    expected = specs(m, any_event)
    assert list(r["functions"]) == list(expected)
    assert len(r["tables"]) == (0 if any_event else 2)
    for which, tab in zip(("off", "on"), r["tables"]):
        check_table(tab, r, m, which)
    for k, spec in expected.items():
        f = r["functions"][k]
        assert set(f) == {"off", "on", "point"}
        off, on = f["off"], f["on"]
        validate(off, m["n"])
        validate(on, m["n"])
        if any_event:
            assert f["point"] is None
            if target["full"]:
                assert not on["shown"], ("B4", k)
            if k in ("T", "dT"):
                assert on == r["estimates"][spec[0][0]]
        else:
            point = f["point"]
            validate(point, m["n"])
            assert point["status"] == "constant_node_plugin" and not point["shown"]
            assert all(
                point[field] == off[field]
                for field in ("psi", "se", "variance", "curve", "dfs", "rest")
            )
        hit = (
            build and not any_event and off["shown"] and decide(m, spec, r["estimates"])
        )
        assert on == (f["point"] if hit else off), (
            "decision",
            k,
            hit,
            off["status"],
            on["status"],
        )
        if not target["full"]:
            assert on == off, ("B2", k)
        if (
            build
            and not any_event
            and target["full"]
            and k in ("T", "S", "logT", "seen", f"table/{lab}/{m['K']}")
        ):
            if target["paid"]:
                assert on == off
            else:
                assert not on["shown"], ("B3", k)


def gaps(method, a, b, worst):
    for field in ("psi", "se"):
        gap = abs(a[field] - b[field])
        assert math.isfinite(gap) and gap <= 1e-9
        worst[field] = max(worst[field], gap)
        if method == "iterated_mean":
            assert a["se"] > 0 or gap == 0
            scaled = gap / a["se"] if a["se"] else 0.0
            assert scaled <= 1e-12
            worst[field + "_scaled"] = max(worst[field + "_scaled"], scaled)
    for field in ("variance", "curve", "dfs", "status", "shown", "support", "label"):
        assert a[field] == b[field], field
    x, y = a["display"], b["display"]
    assert x.keys() == y.keys()
    dp, ds = abs(a["psi"] - b["psi"]), abs(a["se"] - b["se"])
    df = x.get("effective_df", x.get("reference_df"))
    if df == "infinite":
        df = None
    for key, left in x.items():
        right = y[key]
        if left == right:
            continue
        # No numeric allowance for marks, metadata or an unchanged input pair.
        assert not isinstance(left, str) and not isinstance(right, str), key
        assert dp or ds, key
        if key == "psi":
            assert (left, right) == (a["psi"], b["psi"])
        elif key in ("std_err", "plugin_std_err"):
            assert (left, right) == (a["se"], b["se"])
        elif key in (
            "ci_lower",
            "ci_upper",
            "plugin_interval_lower",
            "plugin_interval_upper",
        ):
            # B1 caps each endpoint by the triangle inequality for psi +/- c SE.
            assert abs(left - right) <= dp + reference_quantile(0.05, df) * ds, key
        elif key == "p_value":
            # Only the ordinary zero-null Wald tail is determined by this pair.
            assert x["interval_scale"] == "identity" and not x.get("rule_widened")
            assert a["se"] > 0 and b["se"] > 0
            p = two_sided_pvalue(a["psi"], a["se"], df=df)
            q = two_sided_pvalue(b["psi"], b["se"], df=df)
            assert abs(left - right) <= abs(p - q), key
        else:
            raise AssertionError(key)


def compare_rows(rows, method, part, i, nonce, mode, counts, worst):
    assert len(rows) == 3
    d, m = sample(b_seed(mode, part, i), method)
    w = d.wt.to_numpy(dtype=float)
    expected_weights = w * (len(w) / w.sum())
    risk = np.column_stack(
        [np.ones(len(d), dtype=bool)] + [d[f"E{h}"] == 0 for h in range(1, m["K"])]
    )
    observed = np.where(risk, d.A.to_numpy()[:, None], np.nan)
    plans = {}
    for key, first in ((m["label"], 1 if m["static"] else d.W), ("ctl", 0)):
        # One baseline decision. The unused later columns reproduce held data.
        values = np.nan_to_num(observed)
        values[:, 0] = first
        plans[key] = values

    def exact(encoded, expected):
        dtype, shape, raw = encoded
        assert dtype == expected.dtype.str and shape == list(expected.shape)
        assert b64decode(raw, validate=True) == expected.tobytes()

    for run, row in zip(RUNS, rows, strict=True):
        assert set(row) == set("index nonce run part method input causes any".split())
        assert (row["index"], row["nonce"], row["run"], row["part"], row["method"]) == (
            i,
            nonce,
            run,
            part,
            method,
        )
        assert row["input"] == m
        exact(row["causes"]["weights"], expected_weights)
        exact(row["causes"]["treatment"], observed)
        for label, values in plans.items():
            exact(row["causes"]["plans"][label], values)
        for tag in ("causes", "any"):
            check_fit(row[tag], m, tag == "any", run == "build")
        for key in ("treatment", "weights", "plans"):
            assert row["causes"][key] == row["any"][key]
    full = m["paths"][m["label"]]["full"]
    counts["full" if full else "nonfull"] += 1
    counts["paid"] += int(m["paths"][m["label"]]["paid"])
    for a, b in combinations(rows, 2):
        for tag in ("causes", "any"):
            u, v = a[tag], b[tag]
            for field in (
                "plans",
                "treatment",
                "weights",
                "converged",
                "fit_status",
                "carried",
            ):
                assert u[field] == v[field]
            for k, e in u["estimates"].items():
                gaps(method, e, v["estimates"][k], worst)
                counts["estimate_pairs"] += 1
            for k, f in u["functions"].items():
                g = v["functions"][k]
                gaps(method, f["off"], g["off"], worst)
                if tag == "causes":
                    gaps(method, f["point"], g["point"], worst)
                    hit = (
                        b["run"] == "build"
                        and f["off"]["shown"]
                        and decide(m, specs(m, False)[k], u["estimates"])
                    )
                    gaps(method, f["point"] if hit else f["on"], g["on"], worst)
                else:
                    gaps(method, f["on"], g["on"], worst)
                counts["function_pairs"] += 1
    for f in rows[-1]["causes"]["functions"].values():
        if f["off"]["shown"]:
            counts["retained" if f["on"]["shown"] else "changed"] += 1


def compare(folder, mode, method, part, nonce):
    hashes = settings(mode)
    indices = index_list(method, mode)
    paths = [folder / f"{method}-{part}-{run}" for run in RUNS]
    manifests = [read(p.with_suffix(".json").read_text()) for p in paths]
    preflight(manifests)
    for k, (item, run) in enumerate(zip(manifests, RUNS, strict=True)):
        assert (
            item["hashes"] == hashes
            and item["nonce"] == nonce
            and item["rows"] == len(indices)
        )
        assert (item["mode"], item["run"], item["method"], item["part"]) == (
            mode,
            run,
            method,
            part,
        )
        assert item["revision"] == git(
            ROOT / ("tmle" if k == 2 else "base"), "rev-parse", "HEAD"
        )
        assert read(paths[k].with_suffix(".exit").read_text()) == [nonce, 0]
    counts, worst = Counter(), Counter()
    with ExitStack() as stack:
        files = [
            stack.enter_context(p.with_suffix(".jsonl").open(encoding="utf8"))
            for p in paths
        ]
        for i in indices:
            try:
                compare_rows(
                    [read(f.readline()) for f in files],
                    method,
                    part,
                    i,
                    nonce,
                    mode,
                    counts,
                    worst,
                )
            except Exception as exc:
                exc.add_note(f"{method} part {part} index {i}")
                raise
        assert all(f.read() == "" for f in files)
    assert counts["estimate_pairs"] and counts["function_pairs"]
    result = dict(
        nonce=nonce, counts=counts, worst=worst, peak=max(x["peak"] for x in manifests)
    )
    write(folder / f"{method}-{part}-comparison.json", result)
    print(method, part, result)


if __name__ == "__main__":
    check_env()
    mode, method, part, folder, nonce = sys.argv[1:]
    assert method in METHODS and part in ("0", "1")
    compare(Path(folder), mode, method, int(part), nonce)
