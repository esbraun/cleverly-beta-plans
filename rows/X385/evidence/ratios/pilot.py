from ratios import *
from cleverly.inference import Transform
from cleverly.inference.influence import interval_reference
from dataclasses import replace
from audit import report


def one(j):
    c = ["natural", "empty_shared"][j % 2]
    r, n, t = sample(c, np.random.default_rng([27010111, j]))
    h, m, e = check(r, n)
    tr = Transform("log", np.log, np.exp, lambda x: 1 / x)
    z = r.contrast(lambda v: v[0] / v[1], n, transform=tr)
    a, b = [r.estimates[x] for x in n]
    q = {x: p._before_level or p for x, p in zip(n, (a, b))}
    off = ratio_contrast(
        q, *n, kind="rr", n=r.n, name=e.name, alpha=e.alpha, own_target=True
    )
    if m == "unpaid":
        assert off._contrast.decisions > 1 and off._hidden > 0 and off._added == 0
        assert np.sqrt(1 + off._hidden / off.variance) <= 1.3 * (1 + 1e-9)
    if m in ("paid", "zero"):
        _, rev, f = check(r, n[::-1])
        assert rev == m and np.allclose(f.ci, 1 / np.array(e.ci[::-1]))
        assert np.allclose(f.influence_curve, -e.influence_curve)
        assert np.isclose(e.std_error**2, e.variance + e._added)
        ref = interval_reference(e, psi=e.psi * 1.01)
        assert np.allclose(ref.std_error, e.std_error)
        for k in ("rr", "or"):
            for idx in n:
                for p in (0.0, 1.0, 1e-6, 1 - 1e-6):
                    try:
                        v = ratio_contrast(
                            {**q, idx: replace(q[idx], psi=p)},
                            *n,
                            kind=k,
                            n=r.n,
                            name=e.name,
                        )
                    except ValueError:
                        assert p == 0 or (k == "or" and p == 1)
                    else:
                        assert p > 0 and (p < 1 or k == "rr")
    return (
        c,
        h,
        m,
        int(not z.supplies_inference),
        int(e.supplies_inference and e.ci[0] <= t <= e.ci[1]),
        off._hidden,
        off._added,
        off._hidden_factor,
    )


if __name__ == "__main__":
    run("pilot", 80, one)
    for c, g in pd.read_csv(root / "pilot.csv", header=None).groupby(1):
        print(c, g.groupby([2, 3, 4]).size())
        report("returned", g.loc[g[3].isin(["zero", "paid"]), 5])
        report("no hit", g.loc[g[2] == 0, 5])
