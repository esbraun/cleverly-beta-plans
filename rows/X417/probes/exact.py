"""Rational diagnostic on distinct rows. Run beside repro.py."""
from itertools import permutations
from math import nextafter

from repro import F, np, t

cut = F(1e-9)


def judge(x, counts):
    # Repeated rows enter only as multiplicities. Work on exact binary inputs.
    a = np.array([[F(float(v)) for v in row] for row in x])
    a = a / abs(a).max(0)
    p = a.shape[1]
    gram = a.T @ (a * counts[:, None])
    aug = np.c_[gram, np.eye(p, dtype=int)]
    for j in range(p):
        aug[j] = aug[j] / aug[j, j]
        for i in range(p):
            if i != j:
                aug[i] -= aug[i, j] * aug[j]
    inv = aug[:, p:]
    assert gram.trace()*inv.trace()*(100*F(2)**-52)**2 < cut**2
    h = a @ inv
    ratios = abs(h) / abs(h).max(0)
    return ratios, h @ a.T


def check(x, counts):
    ratios, proj = judge(x, counts)
    p = x.shape[1]
    for j in permutations(range(p)):
        order = list(j)
        for units in (np.ones(p), np.resize([-2., .125, 1024., .5], p)):
            b, q = judge(x[:, order]*units, counts)
            assert np.array_equal(b, ratios[:, order]) and np.array_equal(proj, q)
    for r in permutations(range(len(x))):
        k = list(r)
        b, q = judge(x[k], counts[k])
        assert np.array_equal(b, ratios[k])
        assert np.array_equal(q, proj[np.ix_(k, k)])
    return ratios, proj


def fitted(name, d, gap=2., opposite=False):
    z = t["panel"]()
    if name != "common":
        z.loc[z.index >= 80, "W"] = 0
    if name == "balanced":
        z.loc[z.index[z.W == 0][0], "W"] = 1
        z.loc[z.W == 0, "V"] = np.arange(554) % 2
    v, w = z.V.to_numpy(), z.W.to_numpy()
    f = 1-1e-10 if name == "columns" else 1.
    x = np.array([[1, 0, 0, 0], [f, d, 0, 0], [f, -d, 0, 0],
                  [0, 1, 0, 0], [0, 0, 1, 1], [0, 0, 1, 1-gap]])
    ids = np.r_[np.where(w, 3, v+int(opposite)), np.where(w, 4+v, 0 if opposite else 2)]
    n = np.bincount(ids)
    b, q = check(x, n)
    y = b[3, 0]
    print(name, format(float(y), ".17g"), y > cut, "cross", any(q[:3, 3] != 0))
    if name == "balanced":
        assert y == 0
    if name in ("edge", "ulp0"):
        for k in range(1, 100):
            other = judge(x*[1, k, 1, 1], n)[0][3, 0]
            if (other > cut) != (y > cut):
                print("rounded unit", k, float(y-cut), float(other-cut))
                break


for case in ("rare", "common", "columns"):
    fitted(case, 7.5e-10)
fitted("gap", 2e-10, .0006)
for case in ("opposite", "balanced"):
    fitted(case, 3e-10, .0007, True)
d = 45/272*1e-9
for i in range(12):
    fitted("edge" if i == 1 else f"ulp{i}", d)
    d = nextafter(d, 0)
x = np.array([[1., 0], [0, 7], [.5, .5*nextafter(1e-9, 1)*7]])
for u in ([1., 1.], [1e-6, 1e6], [1e6, 1e-6]):
    a = x*u
    check(a, np.ones(3, int))
    print("units", 2*F(a[2, 1])/F(a[1, 1]) > cut)
x = np.array([[1., 0], [1, 5e-10], [0, 1]])
assert check(x, np.ones(3, int))[1][1, 2] != 0
print("zero slope, joined, no positive-slope solve")
