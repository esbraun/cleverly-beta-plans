from pathlib import Path

p = Path("tests/studies/evidence/descriptions.py")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, old[:80]
    s = s.replace(old, new)


rep(
    '''    "duration_logit": "the treatment-duration coefficient of a logit working model",
''',
    '''    "duration_logit": "the treatment-duration coefficient of a logit working model",
    "mix": "the contrast of the known policy mix against the label low",
    "policy_risk_h2": "the cumulative risk at t = 2 of a known policy on the survival law",
    "msm_policy": "the dose coefficient of a working model over low, mix and taper",
    "primary": "the five primary estimands of the known-policy study",
''',
)
rep(
    '''    "cleverly-cross-fitted-ltmle-msm": "`cleverly` cross-fitted longitudinal MSM projection",
''',
    '''    "cleverly-cross-fitted-ltmle-msm": "`cleverly` cross-fitted longitudinal MSM projection",
    "cleverly-stochastic-categorical-ltmle": (
        "`cleverly` ordinary LTMLE under known stochastic categorical policies"
    ),
''',
)
rep(
    '''REGIMENS: dict[str, str] = {
    "always": "treat at both times",''',
    '''REGIMENS: dict[str, str] = {
    "always": "treat at both times",
    "mix": "draw each arm from a known policy at both times",
    "taper": "assign the high arm first, then draw from a known policy",''',
)
rep(
    '''    "density_necessity": "the declared stochastic intervention density determines the target",
''',
    '''    "density_necessity": "the declared stochastic intervention density determines the target",
    "policy_necessity": "the declared longitudinal policy densities determine the target",
    "randomizer_projection": (
        "the integrated policy estimator is the projection of the estimator that records the "
        "randomizer, so its spread is no larger"
    ),
''',
)
rep(
    '''    ("density_necessity", "declared"): (''',
    '''    ("policy_necessity", "declared_policy"): (
        "the recursion integrates over the declared policy at each node",
        "bias interval inside the equivalence margin",
    ),
    ("policy_necessity", "uniform_control"): (
        "the same fit replaces each declared policy with a uniform distribution",
        "bias interval must fall entirely outside the margin",
    ),
    ("randomizer_projection", "integrated"): (
        "the integrated estimator, with the policy-weighted recursion and the ratio q / g",
        "bias interval inside the equivalence margin; the sd ratio bound below one",
    ),
    ("randomizer_projection", "recorded_randomizer"): (
        "the same sample with a recorded uniform randomizer per node and the rule that reads it",
        "bias interval inside the equivalence margin",
    ),
    ("crossfit_overfitting", "cross_fitted_policy_ltmle"): (
        "five-fold policy LTMLE with fully grown outcome trees",
        "SE ratio clears the overfitting floor and stays inside the sanity band",
    ),
    ("density_necessity", "declared"): (''',
)
p.write_text(s, encoding="utf-8", newline="\n")
print("ok")
