from tests.unit.test_arm_leverage import _replay_fit, _replay

for opts in [
    dict(cross_fit=False),
    dict(n_folds=5),
    dict(treated=0.5, cross_fit=False),
]:
    fit = _replay_fit(**opts)
    print(opts)
    for e in (fit["ate"], _replay(fit)["ate"]):
        print(e.variance, [(i.code, i.where, i.count) for i in e.cautions])
