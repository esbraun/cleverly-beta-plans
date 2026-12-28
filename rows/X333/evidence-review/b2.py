"""B2: does the median over repeats depend on the coding with no singular fold, on the shipped default scheme?"""
from checklib import *
from singular_fold import frame
for scheme in ("pooled", "fold"):
    for rare in (10, 60):
        for seed in (42, 43):
            out = []
            for add in (0., 1.):
                f = frame(seed, 300, None, rare); f["V"] += add
                r = TMLE(outcome_learner=CodingFree(add, 1 + add), treatment_learner=DummyClassifier(), n_folds=5, repeats=5, random_state=1,
                         simultaneous=False, targeting_scheme=scheme, q_bounds=(-10., 25.), **axis("difference")).fit(
                    f, outcome="Y", treatment="A", covariates=["V", "W"]).single()
                e = list(r.estimates.values()); out.append((e[0].psi + add * e[1].psi, e[1].psi, e[0].plugin_std_error if add == 0 else 0))
            print(scheme, "rare", rare, "seed", seed, "at V=0: %.8f %.8f" % (out[0][0], out[1][0]), "diff/se %.1e" % ((out[1][0] - out[0][0]) / out[0][2]), "slope diff %.0e" % (out[1][1] - out[0][1]))
