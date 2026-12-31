from base import *
from dataclasses import replace

original = LTMLE._resolve_tilts
seen = []


def patch(self, data, plans):
    out = []
    for p, q in zip(plans, original(self, data, plans)):
        if p.has_tilt and p.fold_plans:
            q = replace(q, fold_plans=original(self, data, p.fold_plans))
        if q.fold_plans:
            seen.append(q)
        out.append(q)
    return tuple(out)


def compare(a, b):
    assert (a.inference, a.supplies_inference) == (b.inference, b.supplies_inference)

    def eq(x, y):
        np.testing.assert_allclose(x, y, rtol=1e-10, atol=1e-11)

    assert a.support.label == b.support.label
    eq(a.psi, b.psi)
    eq(a.influence_curve, b.influence_curve)
    eq(a.variance, b.variance)
    if a.supplies_inference:
        eq(a.ci, b.ci)
    if a.jackknife:
        assert not a.jackknife.failed_refits and not b.jackknife.failed_refits
        for key in ["clusters", "leave_one_out", "matrix"]:
            eq(
                getattr(a.jackknife.covariance, key),
                getattr(b.jackknife.covariance, key),
            )


def pair(make, **kw):
    results = []
    plans = []
    for tilt in (T, S):
        seen.clear()
        nodes, calls = make(tilt)
        r = run(nodes, **kw)
        results.append(r)
        plans.append(list(seen))
        print("tilt" if tilt is T else "known", len(seen), calls, flush=True)
    for a, b in zip(*plans, strict=True):
        for p, q in zip([a, *a.fold_plans], [b, *b.fold_plans], strict=True):
            assert not p.has_tilt
            assert p.point_mass_nodes == q.point_mass_nodes
            np.testing.assert_allclose(p.values, q.values, rtol=1e-12, atol=1e-12)
            for t in range(1, 3):
                if q.is_policy_node(t):
                    np.testing.assert_allclose(
                        p.policy_at(t), q.policy_at(t), rtol=1e-12, atol=1e-12
                    )
    for a, b in zip(*(r.estimates.values() for r in results), strict=True):
        compare(a, b)
        print(
            a.psi,
            a.inference,
            a.ci if a.supplies_inference else "-",
            str(a.support)[:90],
            np.max(abs(a.influence_curve - b.influence_curve)),
        )
        if a.jackknife:
            print(a.jackknife.covariance.leave_one_out[:, 0])
    return results


def mixed(t):
    f, c = script()
    return (t, f), c


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    LTMLE._resolve_tilts = patch
    start = time.process_time()
    for v in (None, "influence_curve", "jackknife"):
        pair(mixed, v=v)
    print("cpu", time.process_time() - start)
