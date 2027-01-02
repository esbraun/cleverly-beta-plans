from pathlib import Path
p=Path("tmle/tests/unit/test_cluster_attributable.py")
s=p.read_text().replace('    x = result["paf"]','''    # In extrap the PAR slope still wins. Make the exact movement decisive
    # on a different law with a small group and alternating unit sizes.
    rng = np.random.default_rng([781045221, 57, 8])
    w = rng.binomial(1, 0.077, 840)
    a = rng.integers(0, 2, 840)
    r = rng.binomial(1, np.where(a * w, 0.003, 0.83))
    y = rng.binomial(1, 0.13 + 0.07 * a + 0.17 * w)
    small = pd.DataFrame(
        dict(W=w, A=a, R=r, Y=np.where(r, y, np.nan), Z=np.repeat(np.arange(210), [1, 7] * 105))
    )
    assert not r[(w == 1) & (a == 1)].any()
    par = fit(small, id="Z")["par"]
    x = result["paf"]''',1).replace('    assert old["par"].ci == result["par"].ci','''    assert old["par"].ci == result["par"].ci
    control = fit(small, id="Z")["par"]
    assert par.psi == control.psi
    assert par._added > control._added
    assert par.ci[0] < control.ci[0] < control.ci[1] < par.ci[1]


def test_signed_par_empty_folds():
    from tests.unit.test_correlated_contrast_interval import _record

    # A common endpoint cancels from O'-B' on the received reference arm.
    # Signed changes .4 and -.2 average to .1, even with unequal fold sizes.
    arm = _record(np.ones(7, int), np.full(7, np.nan), 1.0, g=np.full(7, 0.99))
    natural = replace(arm, chances=(np.tile([0.01, 0.99], (7, 1)),), response=np.ones((7, 2)))
    ratio = ((3, 0.6, 0.2, np.full(3, 0.6), np.full(3, 0.2)),
             (4, 0.3, 0.5, np.full(4, 0.3), np.full(4, 0.5)))
    # The same unit contributes .3 and -.1. Its averaged noise is .1.
    curve = np.repeat([0.1, -0.025], [3, 4])
    gross = h.observed_variance(
        arm, natural, 0.05, (-1.0, 1.0), ratio=ratio,
        grouped=(np.zeros(7, int), (np.zeros(7), curve)), fraction=False,
    )
    z = h.reference_quantile(0.05)
    # The unreceived arm contributes its .01 slope floor.
    assert gross == pytest.approx((0.01**2 + 0.1**2 + 2 * z * 0.1**2) / z**2, abs=1e-14)
''')
s=s.replace('    assert bound == pytest.approx((0.975 / 3 / h.reference_quantile(0.05)) ** 2)','''    assert bound == pytest.approx((0.975 / 3 / h.reference_quantile(0.05)) ** 2)
    # On the native grouped path, a responding cut retains just the slope.
    native = h.observed_variance(
        arm, natural, 0.05, (-1.0, 1.0),
        ratio=((6, 0.0, y.mean(), np.zeros(6), y),),
        grouped=(np.array([0, 0, 0, 0, 1, 2]), (np.zeros(6), y)),
        fraction=False,
    )
    assert native == pytest.approx((0.975 * 0.1 / h.reference_quantile(0.05)) ** 2)''')
p.write_text(s)
