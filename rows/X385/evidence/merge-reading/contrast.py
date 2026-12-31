import warnings
from pathlib import Path

import cleverly
import numpy as np

assert Path(cleverly.__file__).resolve().is_relative_to(Path.cwd() / "src")
warnings.simplefilter("ignore")

import sys
from dataclasses import replace
from itertools import product
from unittest.mock import patch

from cleverly.estimators.serialize import dumps, loads
from cleverly.inference import _incidence as inc
from cleverly.inference.delta import Transform
from cleverly.inference.results import smooth_contrast as smooth
from tests.unit import test_constant_level as c
from tests.unit import test_longitudinal_incidence_total as i


def sub(x):
    return x[0] - x[1]


def grad(x):
    return np.array([1.0, -1.0])


def read(items, names, alpha):
    return smooth(items, sub, names, n=items[names[0]].n, alpha=alpha, gradient=grad)


def snapshot(e):
    return (
        e.inference,
        e.support,
        e._restored,
        e._incidence,
        e.alpha,
        np.array(
            [
                e.psi,
                *(
                    (e.std_error, *e.ci)
                    if e.supplies_inference
                    else (e.plugin_std_error, *e.plugin_interval)
                ),
                e._added,
            ]
        ).tobytes(),
        e.influence_curve.tobytes(),
    )


seen = set()


def trace(frame, event, arg):
    if frame.f_code.co_name == "level_difference":
        if event == "return":
            seen.add(frame.f_lineno)
        return trace


def grid(label, r, keys, show, restore=False, leaves=False):
    memo = {}
    for saved, f in enumerate((r, loads(dumps(r)))):
        for reverse, alpha, stored in product(
            (False, True), (0.05, 0.1), (False, True)
        ):
            order = keys[::-1] if reverse else keys
            items = f.estimates if stored else {k: f[k] for k in keys}
            sys.settrace(trace)
            x = read(items, order, alpha)
            sys.settrace(None)
            assert x.alpha == alpha and bool(x.supplies_inference) == show, (
                label,
                x.inference,
            )
            assert x._restored == restore and bool(x._incidence) == leaves
            assert x._incidence == inc.combine([items[k] for k in order], grad(None))
            assert np.isclose(x.psi, items[order[0]].psi - items[order[1]].psi)
            key = reverse, alpha, stored
            if saved:
                assert memo[key] == snapshot(x)
            else:
                memo[key] = snapshot(x)
            if stored and show:
                assert np.allclose(
                    x.ci, np.frombuffer(memo[reverse, alpha, False][-2])[2:4]
                )
            if reverse and show:
                assert np.allclose(
                    x.ci, -np.frombuffer(memo[False, alpha, stored][-2])[2:4][::-1]
                )
    print(label, 16, x.inference, "returned", x._restored, "leaves", len(x._incidence))


r, e = c._level_pair()
names = [p.name for p in e.components]
grid("level", r, names, True, True)
d = c.panel(0, True)
d.loc[d.index[(d.A == 1) & (d.W == 1)][:25], "Y"] = 1
grid("ordinary", c.fit(d, binary=True, reference="never"), names, True)
for dual in (False, True):
    d = i.panel(150)
    if dual:
        mask = (d.W == 1) & (d.A == 1)
        for j in ("1", "2"):
            d.loc[mask, "Q" + j] += d.loc[mask, "P" + j]
            d.loc[mask, "P" + j] = 0
    f = i.fit(d)
    keys = [i.names()[0], i.names("ctl")[0]]
    assert f[keys[0]].supplies_inference != dual
    assert not f[keys[0]]._before_level
    grid("two screens" if dual else "incidence", f, keys, not dual, leaves=True)
    for saved, alpha, reverse, stored, transform in product(
        (False, True), (0.05, 0.1), (False, True), (False, True), (False, True)
    ):
        g = loads(dumps(f)) if saved else f
        order = i.names()[::-1] if reverse else i.names()
        items = g.estimates if stored else {k: g[k] for k in order}
        total = smooth(
            items,
            np.sum,
            order,
            n=g[order[0]].n,
            alpha=alpha,
            scale="level",
            gradient=np.ones_like,
            transform=Transform.log() if transform else None,
        )
        assert (
            inc.withhold(total._incidence, False)
            and total.inference == "constant_node_plugin"
        )
        assert total.alpha == alpha and bool(total.transform) == transform
    print("totals", 32, total.inference)
    if not dual:
        leaves = total._incidence

# Controlled join. Only public arms get the full terminal path.
for saved, reverse, stored, alpha in product(
    (False, True), (False, True), (False, True), (0.05, 0.1)
):
    g = loads(dumps(r)) if saved else r
    items = dict(g.estimates) if stored else {k: g[k] for k in names}
    items[names[0]] = replace(g[names[0]], _incidence=leaves)
    order = names[::-1] if reverse else names
    with patch.object(inc, "withhold", wraps=inc.withhold) as gate:
        x = read(items, order, alpha)
        assert (
            gate.call_count == 1
            and x.inference == "constant_node_plugin"
            and not x._restored
        )
        assert x._incidence and not x._added
    with patch.object(inc, "withhold", return_value=False):
        assert read(items, order, alpha)._restored
print("forced overlap", 16, "veto and control")
sys.settrace(trace)
for veto in (
    replace(e, _level_loss=None),
    replace(e, inference="constant_node_plugin"),
):
    x = read(dict(r.estimates) | {e.name: veto}, names, 0.05)
    assert not x.supplies_inference
with patch(
    "cleverly.inference.influence._matches_difference", side_effect=[True, False]
):
    assert not read(r.estimates, names, 0.05).supplies_inference
sys.settrace(None)
print("helper returns", sorted(seen))
assert seen == {1352, 1358, 1363, 1364, 1398, 1399}
