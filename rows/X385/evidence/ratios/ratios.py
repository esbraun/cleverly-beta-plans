from common import *
import tests.studies.policy_ratio_interval as S
from cleverly.inference._hidden import hidden_variance, _groups
from cleverly.inference.results import ratio_contrast

cells = "empty_shared shared_event natural shared_rare two_ways empty_side early_event two_parts hidden_side regimens".split()


def sample(c, rng):
    if c in S.POINT:
        r, n, t, _ = S._point(c, rng)
    else:
        r, l, u = S._nodes(c, rng)
        n = [
            next(
                k
                for k in reversed(list(r.estimates))
                if k.startswith(("ey", "risk_")) and x in k
            )
            for x in l
        ]
        t = np.exp(u)
    return r, n, t


def check(r, n, k="rr"):
    e = r.ratio(*n, kind=k)
    a, b = [r.estimates[x] for x in n]
    hits = int(bool(a._level_hits)) + 2 * int(bool(b._level_hits))
    if not hits:
        return hits, "base", e
    if not (0 < a.psi < 1 and 0 < b.psi < 1):
        return hits, "edge", e
    if any(
        p._level_hits
        and (
            not p._before_level
            or p.inference not in ("constant_node_plugin", "constant_arm_cell_plugin")
        )
        for p in (a, b)
    ):
        return hits, "other", e
    private = {x: p._before_level or p for x, p in zip(n, (a, b))}
    if not all(p.supplies_inference for p in private.values()):
        return hits, "parent", e
    c = ratio_contrast(
        private, *n, kind=k, n=r.n, name=e.name, alpha=e.alpha, own_target=True
    )
    if not c.supplies_inference:
        return hits, c.inference, e
    x, y = a._record, b._record
    if (
        not c._contrast
        or not x
        or not y
        or x.splits
        or y.splits
        or not x.compatible(y)
        or x.identical(y)
        or not x.shared(y)
    ):
        return hits, "records", e
    if (
        x.response is not None
        or y.response is not None
        or x.fold_scale is not None
        or y.fold_scale is not None
    ):
        return hits, "design", e
    assert all(
        private[v]._record is p._record and private[v].psi == p.psi
        for v, p in zip(n, (a, b))
    )

    def slope(p):
        return 1 / p if k == "rr" else 1 / (p * (1 - p))

    g = slope(a.psi), -slope(b.psi)
    if not _groups(x, y, c.alpha, g):
        return hits, "empty", e
    B = hidden_variance(x, y, c.alpha, g, require_group=True)
    H = max(0.0, B - (c.node.node_variance if c.node else 0))
    assert B == c._contrast.bound and H == c._hidden and B >= 0
    if H != c._added:
        assert (
            H > 0
            and c._added == 0
            and x.decisions > 1
            and c._hidden_factor <= 1.3 * (1 + 1e-9)
        )
        return hits, "unpaid", e
    if (
        not np.isfinite([*g, B, c.variance, c.inference_value, c.psi, c.pvalue]).all()
        or c.variance < 0
        or c.psi <= 0
        or c.std_error <= 0
    ):
        return hits, "limits", e
    assert np.isclose(c.std_error**2, c.variance + H)
    assert np.allclose(
        c.influence_curve,
        g[0] * a.influence_curve + g[1] * b.influence_curve,
        atol=1e-9,
    )
    if (
        c.interval_scale != "log_skew_t"
        or not np.isfinite([B, c.std_error, *c.ci]).all()
        or c.ci[0] <= 0
    ):
        return hits, "limits", e
    assert a.outcome_family == b.outcome_family == "binomial" and np.allclose(
        c.influence_curve, e.influence_curve
    )
    return hits, "paid" if H else "zero", c


def registered(cell, j):
    stream = np.random.SeedSequence([S.SEED, tuple(S.READS).index(cell), j])
    r, n, t = sample(cell, np.random.default_rng(stream.spawn(2)[0]))
    h, m, e = check(r, n)
    return (
        h,
        m,
        int(e.supplies_inference),
        int(e.supplies_inference and e.ci[0] <= t <= e.ci[1]),
        e._added,
        e.plugin_std_error,
    )


def count(j):
    out = []
    for l, c in enumerate(x for x in S.READS if x.startswith("paf") or x == "tilt_few"):
        v = S._attributable(c, np.random.default_rng([27010101, j, l]), 27010102 + j)
        out.extend(
            [sum(y["lost"] for y in v.values()), sum(y["withheld"] for y in v.values())]
        )
    return out


if __name__ == "__main__":
    for c in sys.argv[1:]:
        if c == "count":
            run("attrib", 100, count)
        else:
            assert c in cells
            run(c, 4000, lambda j: registered(c, j))
