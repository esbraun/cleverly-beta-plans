"""X385 conditional search. Amounts in n times risk difference units."""
from fractions import Fraction as F
from itertools import product

q = F(39, 40)


def cases():
    for s, d, t in product(range(1, 6), repeat=3):
        if s+d >= 3 and t >= 2:
            for r in (5, 7, 8, 9):
                yield s, d, t, F(r, 10)


def prefix(s, d, t, g, b):
    # Only the first S row has A=1 in S+D. Its next X choice is 1.
    early = s+d
    load = 1/(g*b)
    shared = min(early, load, 1/g)
    return q*(early+load-shared)


laws = list(cases())
assert len(laws) == 384
assert sum(q*max(s+d, s+t) < r*(s+d+t) for s,d,t,r in laws) == 218
for g in (F(1,2), F(3,4)):
    pay = [prefix(s,d,t,g,F(2,s+t)) for s,d,t,r in laws]
    print("g", g, "eight", float(prefix(1,2,2,g,F(2,3))),
          "below union", sum(a < q*(s+d+t) for a,(s,d,t,r) in zip(pay,laws)),
          "below shift", sum(a < r*(s+d+t) for a,(s,d,t,r) in zip(pay,laws)))

import numpy as np
from cleverly.inference import _hidden as h
from cleverly.inference.delta import reference_quantile


def verify(s, d, t, g, b):
    # X385 search.py paths S,D,T,U,C. Extra S rows take 00.
    group = np.repeat(np.arange(5), [s, d, t, 2, 1])
    i = np.arange(len(group))
    a = ((i == 0) | (group == 2) | (group == 4)).astype(int)
    z = (i == 0).astype(int)
    y = np.isin(i, [2, s+d+1, len(i)-2, len(i)-1]).astype(float)

    def node(values, p):
        m = np.tile([1-float(p), float(p)], (len(i), 1))
        return h.Node(values, m, m, i >= 0)

    pop = h.Population(i, np.ones(len(i)), y, (2, None), (node(a,g), node(z,b)))

    def policy(paths):
        u, v = np.array([list(path) for path in paths], int)[group].T
        prob = np.where(a, float(g), 1-float(g))*np.where(z, float(b), 1-float(b))
        score = ((a == u) & (z == v))/prob
        p = np.full((len(i), 2), .1)
        return h.PolicyRecord(pop, (np.eye(2)[u], np.eye(2)[v]), (p,p),
                              (np.zeros(len(i)), y-.1), final_score=score)

    x = policy(["11","10","01","00","10"])
    w = policy(["00","00","10","10","10"])
    load = 1/(g*b)
    full = q*load
    floor2 = (q*max(s+d, load))**2 - (load*F(1,10))**2*critical**2
    base = float(full)+np.sqrt(float(floor2))
    for one, zero, counts in ((x,w,(1,0)), (w,x,(0,1))):
        paid = h.hidden_variance(one, zero, .05, level_counts=counts)
        actual = len(i)*float(critical)*np.sqrt(paid)
        assert abs(actual-base) < 1e-10, (s,d,t,actual,base)
    return full, floor2, base


critical = F(float(reference_quantile(.05)))
for g, mult in [(F(1,2), F(2)), (F(3,4), F(2)), (F(3,4), F(8,3))]:
    below = missed = 0
    for s,d,t,r in laws:
        full, floor2, base = verify(s,d,t,g,mult/(s+t))
        union = q*(s+d+t)
        # Clip the exact union to [max(full,floor), full+floor].
        # Compare to the upper end by squaring only positive differences.
        def short(target):
            return target > full and (target-full)**2 > floor2

        below += short(union)
        missed += short(r*(s+d+t))
        trial = min(base, max(float(union), float(full), np.sqrt(float(floor2))))
        assert float(full) <= trial <= base
        if mult == 2:
            plug = float(prefix(s,d,t,g,mult/(s+t)))
            assert max(float(full), np.sqrt(float(floor2))) <= plug+1e-12
            assert plug <= base+1e-12
        if (s,d,t,r) == (1,2,2,F(9,10)):
            print("eight g,b full floor BASE oracle capped", g, mult/3,
                  float(full), np.sqrt(float(floor2)), base, float(union), trial)
    print("capped oracle below union", below, "below shift", missed)
