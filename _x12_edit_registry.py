from pathlib import Path


def edit(path, pairs):
    p = Path(path)
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert old in t, (path, old[:80])
        t = t.replace(old, new, 1)
    p.write_text(t, encoding="utf-8")


edit(
    "tests/studies/evidence/registry.py",
    [
        (
            "    from tests.studies.canonical_longitudinal_msm import STUDY as CANONICAL_LONGITUDINAL_MSM\n",
            "    from tests.studies.canonical_longitudinal_msm import STUDY as CANONICAL_LONGITUDINAL_MSM\n"
            "    from tests.studies.canonical_longitudinal_mtp import STUDY as LONGITUDINAL_MTP\n",
        ),
        (
            "        STOCHASTIC_CATEGORICAL_LTMLE,\n",
            "        STOCHASTIC_CATEGORICAL_LTMLE,\n        LONGITUDINAL_MTP,\n",
        ),
    ],
)
edit(
    "tests/studies/evidence/descriptions.py",
    [
        (
            '    "mix": "the contrast of the known policy mix against the label low",\n',
            '    "mix": "the contrast of the known policy mix against the label low",\n'
            '    "up": "the contrast of the shift up at both nodes against the natural course",\n'
            '    "classifier_route": "the up contrast with its ratio estimated by classification",\n'
            '    "categorical_mtp": "the minus-one policy contrast on the six-level law",\n'
            '    "vector_node": "the vector-node policy contrast on two binary components",\n'
            '    "randomized_mtp": "the contrast of a randomized node-2 shift against the natural course",\n'
            '    "survival_mtp_h2": "the cumulative risk at t = 2 of a policy plan on the survival law",\n'
            '    "msm_mtp": "the dose coefficient of a working model over three continuous plans",\n'
            '    "history": "the contrast of the history-reading plan against the natural course",\n',
        ),
        (
            '    "cleverly-stochastic-categorical-ltmle": (\n',
            '    "cleverly-mtp-ltmle": "`cleverly` LTMLE under modified treatment policies",\n'
            '    "cleverly-stochastic-categorical-ltmle": (\n',
        ),
        (
            '    "categorical_policy_end_of_study": (\n',
            '    "mtp_continuous": "two-node law with a truncated-normal dose at both nodes",\n'
            '    "mtp_continuous_crossfit": (\n'
            '        "the two-node continuous-dose law, cross-fitted over five folds"\n'
            "    ),\n"
            '    "mtp_categorical": "two-node law with six integer treatment levels at both nodes",\n'
            '    "rr_tilt": "two-node law with a binary treatment at both nodes",\n'
            '    "categorical_policy_end_of_study": (\n',
        ),
        (
            '    "mix": "draw each arm from a known policy at both times",\n',
            '    "mix": "draw each arm from a known policy at both times",\n'
            '    "natural": "leave the observed dose unchanged at both times",\n'
            '    "up": "add 0.5 to the dose at both times, capped at 5.5",\n'
            '    "scale at 2": "multiply the second dose by 1.25, capped at 5.5",\n'
            '    "up then history": (\n'
            '        "add 0.5 to the first dose, then add 0.5 to the second where the first exceeds 3"\n'
            "    ),\n"
            '    "minus one": "lower the level by one at both times wherever it stays at least one",\n'
            '    "gated": "lower the second level by one where L2 equals one",\n'
            '    "rr 0.5": "keep each treated unit treated with probability 0.5 at both times",\n'
            '    "random at 2": "add 0.5 to the second dose with probability 0.5",\n'
            '    "vector": "set the second component to zero where both components are one",\n'
            '    "mtp": "risk-ratio tilt 0.5 first, then treat where L2 equals one",\n',
        ),
        (
            '    "policy_necessity": "the declared longitudinal policy densities determine the target",\n',
            '    "policy_necessity": "the declared longitudinal policy densities determine the target",\n'
            '    "inverse_necessity": (\n'
            '        "the declared inverse of a policy piece enters the density ratio of Equation (3)"\n'
            "    ),\n",
        ),
        (
            '    ("policy_necessity", "declared_policy"): (\n',
            '    ("inverse_necessity", "declared_inverse"): (\n'
            '        "the density ratio reads each piece at its declared inverse",\n'
            '        "bias interval inside the equivalence margin",\n'
            "    ),\n"
            '    ("inverse_necessity", "inverse_dropped_control"): (\n'
            '        "the same fit reads each moving piece at the dose itself",\n'
            '        "bias interval must fall entirely outside the margin",\n'
            "    ),\n"
            '    ("crossfit_overfitting", "cross_fitted_mtp_ltmle"): (\n'
            '        "five-fold policy LTMLE with fully grown outcome trees",\n'
            '        "SE ratio clears the overfitting floor and stays inside the sanity band",\n'
            "    ),\n"
            '    ("policy_necessity", "declared_policy"): (\n',
        ),
    ],
)
print("ok")
