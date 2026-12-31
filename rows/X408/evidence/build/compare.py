"""From the workspace root: compare.py base|tmle scratch/snapshot.json."""

import dataclasses as dc
import hashlib
import importlib.machinery
import json
import runpy
import struct
import sys
import warnings
from pathlib import Path

import numpy as np
from overlay import original, overlay

tree, out = sys.argv[1:]
assert tree in {"base", "tmle"}
root = Path(tree).resolve()
assert list(map(Path, sys.path[1:3])) == [root / "src", root]
if tree == "base":
    importlib.machinery.SourceFileLoader.get_code = overlay
import cleverly
import cleverly.longitudinal.estimator as E

importlib.machinery.SourceFileLoader.get_code = original
assert Path(cleverly.__file__).resolve().is_relative_to(root / "src")
print(Path(cleverly.__file__).relative_to(Path.cwd()).as_posix())
t = runpy.run_path("tmle/tests/unit/test_longitudinal_incidence_total.py")
fit, panel, total, names = (t[k] for k in ("fit", "panel", "total", "names"))
warnings.simplefilter("ignore")


def freeze(x):
    if dc.is_dataclass(x):
        return {
            f.name: freeze(getattr(x, f.name))
            for f in dc.fields(x)
            if f.name != "_incidence"
        }
    if isinstance(x, np.ndarray):
        return [
            str(x.dtype),
            list(x.shape),
            freeze(x.tolist())
            if x.dtype.hasobject
            else hashlib.sha256(x.tobytes()).hexdigest(),
        ]
    if isinstance(x, (list, tuple)):
        return list(map(freeze, x))
    if isinstance(x, dict):
        return [[str(k), freeze(v)] for k, v in x.items()]
    if isinstance(x, float):
        return struct.pack("d", x).hex()
    if isinstance(x, np.generic):
        return [str(x.dtype), x.tobytes().hex()]
    if isinstance(x, (set, frozenset)):
        return sorted(map(str, x))
    if callable(x):
        return x.__qualname__
    if x is None or isinstance(x, (int, str)):
        return x
    if hasattr(x, "__dict__"):
        return freeze(vars(x))
    raise TypeError(type(x))


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()


data = {}


def save(group, e, hit=False):
    key = group + "/" + e.name
    assert key not in data, key
    obj = freeze(e)
    obj["plugin_std_error"] = freeze(e.plugin_std_error)
    obj["plugin_interval"] = freeze(e.plugin_interval)
    if not np.isfinite(e.plugin_std_error):
        print("nonfinite input spread", key, e.variance)
    status = obj.pop("inference")
    support = obj.pop("support")
    display = {}
    if obj["bootstrap"]:
        for k in ("withheld", "diagnostic", "support"):
            display[k] = obj["bootstrap"].pop(k)
    data[key] = [
        hit,
        status,
        e.supplies_inference,
        digest(support),
        digest(display),
        {k: digest(v) for k, v in obj.items()},
    ]


for case in (
    "plain",
    "hazard",
    "static",
    "one",
    "repeat",
    "weighted",
    "zero",
    "survive",
    "isotonic",
    "sdr",
    "cluster",
    "refit",
    "linearized",
    "jackknife",
    "msm",
    "log",
    "logit",
    "censored",
    "both",
):
    H = 1 if case == "one" else 2
    static = case in ("static", "jackknife", "refit", "linearized")
    d = panel(150, visits=H, static=static)
    kw = {"visits": H}
    if static:
        kw.update(plans=t["STATIC"], hazard=True)
    if case == "hazard":
        kw.update(hazard=True)
    if case in ("plain", "one", "survive"):
        kw.update(n_bootstrap=40, restricted_horizons=(H + 1,))
    if case == "repeat":
        kw.update(n_folds=5, repeats=3)
    if case == "weighted":
        d.wt = np.linspace(0.2, 3, len(d))
        kw.update(weights="wt")
    if case in ("zero", "survive"):
        t["survivor"](d)
        d.loc[149, "wt"] = float(case == "survive")
        kw.update(weights="wt")
    if case == "cluster":
        kw.update(id="cl")
    if case == "censored":
        d["C1"] = d["C2"] = 1
        d.loc[149, "C2"] = 0
        d.loc[149, ["P2", "Q2"]] = np.nan
        kw.update(censoring=["C1", "C2"])
    if case == "both":
        d.loc[d.P2 + d.Q2 == 0, "Q2"] = 1
    if case == "isotonic":
        kw.update(isotonic=True)
    if case == "sdr":
        kw.update(method=t["L"].SDR)
    if case in ("refit", "linearized"):
        cols = tuple(f"jk{i}" for i in range(10))
        for i, c in enumerate(cols):
            d[c] = np.where(d.index % 10 == i, 0.0, 10 / 9)
        kw.update(
            replicates=t["ReplicateDesign"](columns=cols, type="JK1"),
            replicate_variance=case,
            weights="wt",
        )
    if case == "jackknife":
        d.cl = d.index % 10
        kw.update(id="cl", cluster_variance="jackknife")
    if case in ("msm", "log", "logit"):
        link = "identity" if case == "msm" else case
        kw.update(
            msm=t["MSM"](
                design=t["design"],
                terms=("base", "effect"),
                design_kind="known",
                link=link,
            ),
            horizons=[2],
            reference=None,
        )
    r = fit(d, **kw)
    lost = not static and case != "survive"

    def stored(name):
        return H == 1 and name.startswith("rmst_regimen[rule @")

    for e in r.estimates.values():
        save(case, e, stored(e.name))
    for j, draw in enumerate(r.repeats):
        for e in draw.estimates.values():
            save(f"{case}/draw{j}", e, stored(e.name))
    if case in ("msm", "log", "logit"):
        inv = {
            "log": np.exp,
            "logit": lambda z: 1 / (1 + np.exp(-z)),
            "identity": lambda z: z,
        }[link]
        keys = [
            f"msm_regimen[{term}, {c}]" for c in "PQ" for term in ("base", "effect")
        ]
        save(
            case,
            r.contrast(lambda x: inv(x[0] + 7 * x[1]) + inv(x[2] + 7 * x[3]), keys),
            True,
        )
        continue
    if case in (
        "plain",
        "one",
        "weighted",
        "zero",
        "censored",
        "survive",
        "cluster",
        "isotonic",
    ):
        for j, bound in enumerate([r.config.g_bounds, (0.1, 0.9)]):
            for e in E._refit_bound(r, r.repeats[0], bound).estimates.values():
                save(f"{case}/bound{j}", e, stored(e.name))
    for plan in ("rule", "ctl", "rule vs ctl"):
        hit = (plan == "rule" and lost) or case == "both"
        save(case, total(r, plan, H), hit)
    for j, fn in enumerate(
        (
            lambda x: 1 - x.sum(),
            lambda x: np.log(x.sum()),
            lambda x: x[0] - x[1],
            lambda x: x[0] + 0.9 * x[1],
        )
    ):
        save(f"{case}/fn{j}", r.contrast(fn, names(h=H)), lost and j != 2)
    save(case + "/derived", r.rmst("rule", H + 1), H == 1)
    save(case + "/derived", r.rmst("rule", H + 1, versus="ctl"))
    for row in r.incidence_total().itertuples():
        e = r._linear(
            dict.fromkeys(names(row.regimen, int(row.time)), 1.0),
            name="table",
            scale="level",
        )
        assert row.total == e.psi and row.support == e.support.label
        assert getattr(row, "inference", r.inference_status) == e.inference
        if e.supplies_inference:
            assert freeze(row.std_err) == freeze(float(e.plugin_std_error))
        else:
            assert row.plugin_std_err == e.plugin_std_error and np.isnan(
                getattr(row, "std_err", np.nan)
            )
        save(
            case + f"/{row.regimen}{row.time}",
            e,
            (row.regimen == "rule" or case == "both") and row.time == H and lost,
        )
    print(case, len(data), flush=True)
if tree == "base":
    Path(out).write_text(json.dumps(data))
else:
    before = json.loads(Path(out).read_text())
    assert before.keys() == data.keys()
    changed = 0
    mismatches = []
    for k, (hit, status, shown, sup, disp, fields) in before.items():
        _, after, visible, label, dis, out_fields = data[k]
        if fields != out_fields:
            mismatches.append(
                (k, [f for f in fields if fields[f] != out_fields.get(f)])
            )
        if hit and shown:
            if after != "constant_node_plugin" or visible:
                mismatches.append((k, status, after))
            changed += 1
        elif (status, shown, sup, disp) != (after, visible, label, dis):
            mismatches.append((k, status, after, sup == label, disp == dis))
    print(
        "comparisons",
        len(data),
        "changed",
        changed,
        "unchanged",
        len(data) - changed,
        "discrepancies",
        len(mismatches),
    )
    print(mismatches[:20])
    assert not mismatches
