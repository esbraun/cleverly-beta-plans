CONFIGURATION = {
    "fit": (
        "TMLE(learned_rule=declared_rule(curve, random_state=<fold seed>), n_folds=10, "
        "cv_evaluation=True, targeting_scheme='pooled', g_bounds='auto', "
        "random_state=<fold seed>); primary n = 2000, interval_calibration n = 16000 "
        "(the validation-rule control n = 2000); rows only, repeats=1"
    ),
    "rule_S": (
        "LearnedRule(loss='ep', modifiers=Modifiers(['W1', 'W2'], domains={'W1': (-1, 1)}, "
        "levels={'W2': (0, 1)}), sieve=Sieve(Additive(BSpline(['W1'], 4), Indicators('W2')), "
        "size=4)): the declared sieve, no size chosen"
    ),
    "rule_L": (
        "LearnedRule(loss='ep', modifiers=<the same>, learner=HistGradientBoostingRegressor("
        "max_depth=2, learning_rate=0.1, max_iter=100, early_stopping=False, "
        "random_state=<fold seed>)): the declared final learner, the default sieve's size "
        "chosen by cross-validation"
    ),
    "optimal_value": (
        "the same fit with estimands=['ey_optimal_rule'] and treatment_probabilities=g0 at "
        "non_exceptional (optimal_known_g)"
    ),
    "paired_limit_fit": (
        "each S cell: the same estimator, sample and outer folds with every row's rule fixed at "
        "the S limit rule of its law; truth the limit rule's value"
    ),
    "outcome_learner": (
        "Pipeline(PolynomialFeatures(2, interaction_only=True, include_bias=False), "
        "LogisticRegression(C=1e6, max_iter=5000, tol=1e-10)) on (A, W1, W2)"
    ),
    "treatment_learner": "LogisticRegression(C=1e6, max_iter=1000) on (W1, W2)",
    "laws": "RM30 non_exceptional and misspecified_limit; optimal_known_g at non_exceptional",
    "calibration_r": "12,000 per calibration cell (BUDGETED_R), the point reading of the pooled pilots",
    "truth": (
        "per replication: refit each fold's rule through fit_fold_rule with the recorded inner "
        "seed, require the fit's rule on every validation row, and average the fold rules' "
        "values E Qbar0(d, W) by the trapezoid rule on 4001 points of W1 for each W2"
    ),
    "fold_seed": (
        "primary: stream_seed(record, 'fold_partition', 'primary', scenario, replicate); "
        "property cells: fold_seed(cell, replicate) on the property stream"
    ),
}
