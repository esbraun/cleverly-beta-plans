"""In-process mutations for the X8 implementation review (no source file is edited).

Select with the environment variable X8_MUT.
"""
import os

import numpy as np

MUT = os.environ.get("X8_MUT", "")


def pytest_configure(config):  # noqa: D103
    if not MUT:
        return
    import cleverly.estimators._strata as strata
    import cleverly.estimators.reduced as reduced
    import cleverly.estimators.targeting as targeting
    import importlib; tmle = importlib.import_module("cleverly.estimators.tmle")

    if MUT == "companion_raw_codes":
        def raw(data, companion):
            return np.asarray(companion.strata, dtype=np.int64)
        reduced.companion_stratum_codes = raw
        targeting.companion_stratum_codes = raw
    elif MUT == "unweighted_probabilities":
        def unweighted(data):
            return [float(np.mean(data.strata == c)) for c in range(data.n_strata)]
        targeting.stratum_probabilities = unweighted
        tmle.stratum_probabilities = unweighted
    elif MUT == "nc_no_renormalise":
        original = tmle.natural_course_mean

        def mean(scaled, fit, covariate, weights, observed):
            return original(scaled, fit, covariate, weights * 2.0, observed)
        tmle.natural_course_mean = mean
    elif MUT == "untrainable_noop":
        strata.refuse_untrainable_stratum_folds = lambda data, folds: None
        import cleverly.estimators.drtmle as drtmle
        drtmle.refuse_untrainable_stratum_folds = lambda data, folds: None
    elif MUT == "marginal_ipsi_initial_tilt":
        original = tmle.TMLE._solve_mechanism

        def solve(self, data, nuisance, group, bounds, nuisance_bound):
            marginal, fluctuation, targeted, solved = original(
                self, data, nuisance, group, bounds, nuisance_bound
            )
            if data.has_strata:
                lower = self.nuisance_bound if nuisance_bound is None else float(nuisance_bound)
                marginal = tmle.build_submodel(
                    data, nuisance, group, bounds=bounds, nuisance_bound=lower
                )
            return marginal, fluctuation, targeted, solved
        tmle.TMLE._solve_mechanism = solve
    elif MUT == "obs_score_unblocked":
        original = targeting._missing_observation_score

        def score(data, current, reduced_, weights, bounds, bound, blocks=None):
            s, m = original(data, current, reduced_, weights, bounds, bound, None)
            if blocks is None:
                return s, m
            k = len(blocks.probabilities)
            return np.repeat(s, k) * 0.0, np.repeat(m, k)
        targeting._missing_observation_score = score
    else:
        raise SystemExit(f"unknown mutation {MUT}")
