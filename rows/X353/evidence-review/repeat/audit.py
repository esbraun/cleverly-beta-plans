"""Small deterministic checks of the ordering argument and the label readers."""
import numpy as np
from cleverly.estimators.serialize import dumps, loads
from cleverly.inference.node_variance import analytic_decision_variance, NodeVariance
from cleverly.inference.unseen_history import UnseenShift, UnseenShifts
from cleverly.longitudinal.sequential import BoundaryCell, boundary_cells, boundary_coefficient
from tests.unit._boundary_node_support import loadings_of, half_width
from tests.unit.test_boundary_node_mass import _path_policy, _dose

for m in [1, 5, 10, 20, 100, 500]:
    product = m * (1 - .025 ** (1 / m))
    print(m, product, product / np.log(40))

w = np.repeat([50., 50/99], [100, 9900])
for order in [np.ones(len(w)), None]:
    cell = BoundaryCell(1, w > 0, 0, order=order, mass=w)
    a = loadings_of(w[:, None], [cell], np.ones(len(w)))
    print("one cut" if order is not None else "fallback", a.nodes[0].reach, half_width(a),
          .5 * .02, .98 ** 100)

c = np.zeros(20)
cell = BoundaryCell(1, np.ones(20, bool), 0, mass=np.full(20, .2))
a = loadings_of(c[:, None], [cell], np.ones(20))
assert a.nodes[0].reach is None and half_width(a) == 0
print("no carriers", a.nodes, half_width(a))
c[0] = 1e-180
a = loadings_of(c[:, None], [cell], np.ones(20))
print("one tiny carrier", a.nodes, half_width(a))
assert a.nodes[0].units == 1
np.testing.assert_allclose(half_width(a), .195)

r = _dose()
for key, f in r.fits.items():
    for cell in boundary_cells(f):
        c = np.abs(boundary_coefficient(f, cell.time)) * cell.rows
        print("modified", key, cell.time, cell.order is None, (c > 0).sum(), c.max())
        assert cell.order is None and cell.mass is not None

r = _path_policy()
keys = [f"risk_regimen[plan @ t={k}]" for k in (1, 2, 3)]
for fit in [r, loads(dumps(r))]:
    for record in [fit, fit.repeats[0]]:
        print([(key, record.estimates[key].support.label,
                record.estimates[key].node is not None) for key in keys])
    print(fit.to_frame().support.tolist())
    print("summary lines", [s.strip() for s in str(fit.summary()).splitlines()
                            if "experimental" in s or "supported" in s])
    for e in [fit.contrast(lambda x: x[0]-x[1], [keys[1], keys[0]]),
              fit.ratio(keys[1], keys[0])]:
        print(e.support.label, e.node.gradient, e.node.node_variance)

a = r[keys[2]].node.loadings
flips = old_flips = 0
for i in range(1, 200):
    node = NodeVariance(a, np.ones(len(a.levels)), i / 1e6)
    former = node.influence_variance + node.decision_variance
    revised = analytic_decision_variance(node.variance, node)
    subtract = node.variance - node.node_variance + node.decision_variance
    rule = UnseenShift(UnseenShifts(("x",), np.array([.5 * np.sqrt(former)])), np.ones(1))
    assert revised == former
    flips += int(rule.withholds(former) != rule.withholds(revised))
    old_flips += int(rule.withholds(former) != rule.withholds(subtract))
print("199 equalities, flips now and by subtraction", flips, old_flips)
