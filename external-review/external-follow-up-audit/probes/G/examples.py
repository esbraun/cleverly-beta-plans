"""Deterministic checks of published calculations. No simulation or sampling."""
import numpy as np
from cleverly.sensitivity import evalue_from_rr
from cleverly.sensitivity.marginal import _binary_side
from cleverly.sensitivity.omitted_variable import _confounding_strength

np.random.seed(193)
for risk, expected in [(3.9, 7.26), (1.8, 3.0), (1/3.9, 7.26), (1., 1.)]:
    actual = evalue_from_rr(risk)
    print('RR', risk, 'E observed/expected', actual, expected)
    assert round(actual, 2) == expected
    if risk != 1:
        assert round(actual, 2) != round(max(risk, 1/risk), 2)  # omit root

# Section 5.2.2, nonparametric row. Test the conversion only.
c = _confounding_strength(.04, .03, 1.)
print('401k multiplier observed/expected', c, np.sqrt(.04 * (.03 / .97)))
assert np.isclose(c, np.sqrt(.04 * (.03 / .97)))
assert not np.isclose(c, np.sqrt(.04 * .03))

# Dorn, Guo & Kallus, p. 11 binary law. Two fixed covariate vectors,
# exact conditional expectation over all four (Z,Y) possibilities.
for x1,x2,x3 in [(-.7,-.6,.5),(.8,.7,.4)]:
    p = 1/(1+np.exp(x1 + .5*(x2>0) + .5*x2*x3))
    m = 1/(1+np.exp(.5*x1 + x2 + .25*x2*x3))
    z, y = np.array([[0.,0.,1.,1.],[0.,1.,0.,1.]])
    weights = np.where(z, p, 1-p)*np.where(y, m, 1-m)
    old = [0.,0.]
    for g in (1., 1.5, 2., 3.):
        def arm(prob, indicator, upper):
            return weights @ _binary_side(y, indicator, np.full(4,prob),
                                           np.full(4,m),g,upper).summand
        actual = np.array([arm(p,z,u)-arm(1-p,1-z,not u) for u in (False,True)])
        # Enumerate both caps on the unobserved success probability,
        # applying the lower and upper density-ratio constraint to failures too.
        low = max(m/g, 1-g*(1-m))
        high = min(g*m, 1-(1-m)/g)
        expected = [(1-p)*(low-m)-p*(high-m), (1-p)*(high-m)-p*(low-m)]
        print('binary', x1, g, 'ATE observed/expected', actual, expected)
        assert np.allclose(actual, expected, atol=1e-13, rtol=0)
        assert actual[0] <= old[0]+1e-13 and actual[1] >= old[1]-1e-13
        if g > 1:
            assert not np.allclose(actual[::-1],expected)
        old = actual
