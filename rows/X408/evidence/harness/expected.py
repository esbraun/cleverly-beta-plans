"""Independent first-event scan, function definitions and decisions for B."""

import ast
from itertools import product
from math import fsum

import numpy as np
import pandas as pd
from schedule import HERE, digest

# Read just the law. None of the historical driver is run.
source = HERE.parent / "final_library.py"
(law,) = [
    item
    for item in ast.parse(source.read_text()).body
    if isinstance(item, ast.FunctionDef) and item.name == "draw"
]
scope = {"np": np, "pd": pd}
exec(compile(ast.Module([law], []), str(source), "exec"), scope)
draw = scope["draw"]


def sample(seed, method):
    d, K, cs, static, wt, f = draw(np.random.default_rng(seed))
    label = "one" if static else "rule"
    paths = {}
    cells = []
    for h in range(1, K + 1):
        alive = (d.wt > 0) & (True if h == 1 else d[f"E{h - 1}"] == 0)
        for a in (0, 1):
            rows = alive & (d.A == a)
            cells.append(
                [
                    int(((d[f"E{h}"] == 0) & rows).sum()),
                    *[int((rows & (d[f"{c}{h}"] == 1)).sum()) for c in cs],
                ]
            )
    for p, want in ((label, 1 if static else d.W), ("ctl", 0)):
        mask = (d.wt > 0) & (d.A == want)
        if p == label:
            assert np.array_equal(f, d.A == want)
        seen = []
        for c, h in product(cs, range(1, K + 1)):
            first = (d[f"{c}{h}"] == 1) & (True if h == 1 else d[f"E{h - 1}"] == 0)
            if (mask & first).any():
                seen.append([c, h])
        last = mask & (True if K == 1 else d[f"E{K - 1}"] == 0)
        survivor = bool((last & (d[f"E{K}"] == 0)).any())
        full = bool(last.any() and not survivor)
        paid = bool(
            method == "hazard"
            and (p == "ctl" or static)
            and full
            and len({c for c, _ in seen}) >= 2
            and all(cells[-2 + a][0] == 0 for a in set(d.A[last]))
        )
        paths[p] = dict(seen=seen, full=full, survivor=survivor, paid=paid)
    meta = dict(
        seed=seed,
        K=K,
        cs=cs,
        static=static,
        weighted=wt,
        n=len(d),
        label=label,
        paths=paths,
        cells=cells,
        input=digest(
            [[k, str(v.dtype), v.to_numpy().tobytes().hex()] for k, v in d.items()]
        ),
    )
    return d, meta


def name(p, c, h):
    return f"{'ate' if ' vs ' in p else ('cif' if c else 'risk')}_regimen[{p}{', ' + c if c else ''} @ t={h}]"


def records(m, any_event):
    lab = m["label"]
    parts = {}
    for p, c, h in product(
        (lab, "ctl", lab + " vs ctl"),
        ("",) if any_event else m["cs"],
        range(1, m["K"] + 1),
    ):
        parts[name(p, c, h)] = [
            [q, c, h, 1 - 2 * j, name(q, c, h)] for j, q in enumerate(p.split(" vs "))
        ]
    return parts


def specs(m, any_event):
    lab, K, cs = m["label"], m["K"], m["cs"]
    if any_event:
        cs = ("",)
    levels = [name(lab, c, K) for c in cs]
    diff = [name(lab + " vs ctl", c, K) for c in cs]
    out = {}

    def put(k, keys, f, linear=None, scale="difference"):
        out[k] = (keys, f, linear, scale)

    put("T", levels, lambda x: float(x.sum()), scale="level")
    put("dT", diff, lambda x: float(x.sum()))
    if not any_event:
        put("S", levels, lambda x: 1 - float(x.sum()), scale="level")
        put("1-2", levels[:2], lambda x: x[0] - x[1])
        seen = {c for c, h in m["paths"][lab]["seen"]}
        if len(seen) > 1:
            put(
                "seen",
                [name(lab, c, K) for c in cs if c in seen],
                lambda x: float(x.sum()),
                scale="level",
            )
        put("logT", levels, lambda x: float(np.log(x.sum())))
        if K > 1:
            put(
                "last visit",
                levels + [name(lab, c, K - 1) for c in cs],
                lambda x: float(x[: len(cs)].sum() - x[len(cs) :].sum()),
            )
        for p, h in product((lab, "ctl"), range(1, K + 1)):
            put(
                f"table/{p}/{h}",
                [name(p, c, h) for c in cs],
                np.sum,
                [1.0] * len(cs),
                "level",
            )
        ordered = [k for k in records(m, False) if k.startswith("cif_")]
        for i, f in enumerate(
            (
                lambda x: float(x.sum()),
                lambda x: float(np.log1p(x[0] + x[1])),
                lambda x: float(x[0] - x[-1]),
                lambda x: float((x**2).sum()),
            )
        ):
            put(f"probe{i}", ordered, f)
    for key, arms in (("rmst", [lab]), ("drmst", [lab, "ctl"])):
        keys = [name(p, c, h) for p, h, c in product(arms, range(1, K + 1), cs)]
        coeff = [
            -1.0 if p == lab else 1.0 for p, h, c in product(arms, range(1, K + 1), cs)
        ]
        put(key, keys, None, coeff, "level" if key == "rmst" else "difference")
    return out


def slopes(spec, values):
    keys, f, linear, _ = spec
    if linear is not None:
        return linear
    x = np.array([values[k]["psi"] for k in keys])
    delta = 1e-6 * np.maximum(1.0, abs(x))
    return [
        float((f(x + v) - f(x - v)) / (2 * step))
        for v, step in zip(np.diag(delta), delta, strict=True)
    ]


def decide(m, spec, estimates):
    keys = spec[0]
    b = slopes(spec, estimates)
    assert np.isfinite(b).all()
    parts = records(m, False)
    moves = [
        (p, c, h, sign * s)
        for key, s in zip(keys, b, strict=True)
        for p, c, h, sign, _ in parts[key]
    ]
    gaps = [0.0]
    widths = []
    for plan, path in m["paths"].items():
        if path["paid"]:
            continue
        seen = path["seen"]
        if (
            path["full"]
            and not any(b)
            and {c for c, t in seen}
            <= {c for p, c, h, _ in moves if p == plan and h == m["K"]}
        ):
            return True
        scores = [0.0] if path["survivor"] else []
        for cause, t in seen:
            terms = [v for p, c, h, v in moves if p == plan and c == cause and h >= t]
            score = fsum(terms)
            scores.append(
                score if abs(score) > 1e-6 * fsum(abs(v) for v in terms) else 0.0
            )
        if scores:
            widths.append(max(scores) - min(scores))
            if path["full"] and min(scores) * max(scores) > 0:
                gaps.append(min(map(abs, scores)))
    return max(gaps) > 0 and sum(widths) < 0.999999 * max(gaps)
