"""Probability of a masked last node in one prespecified regimen, iid."""
from math import expm1, log1p

def diff(a, b, n):
    # P(no A, some B) for disjoint categories
    return (1-a)**n * -expm1(n*log1p(-b/(1-a)))

for n in (100, 600):
    for h in (.2, .05, .01):
        z = .2
        # A=1 and event-free after visit one
        f = .5*.8
        p = sum(diff(f*(1-z)*q, f*z*q, n) - diff(f*(1-z), f*z*q, n)
                for q in (h, 1-h))
        print(n, h, p)
