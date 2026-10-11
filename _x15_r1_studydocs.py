from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15")


def edit(rel: str, pairs: list[tuple[str, str]], append: str = "") -> None:
    path = ROOT / rel
    text = path.read_bytes().decode("utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (rel, old[:70])
        text = text.replace(old, new)
    path.write_bytes((text + append).encode("utf-8"))


edit(
    "tests/studies/canonical_known_mechanism.py",
    [
        (
            """equivalent only at the correct outcome regression, so the ATT and ATC are paired there alone,
as a declared construction difference.
""",
            """equivalent only at the correct outcome regression, so the ATT and ATC are paired there alone,
as a declared construction difference.

**Rejected candidates.**  The plan named a ``tmle3`` ``LF_known`` multi-arm pairing and a
``known_g__learned_rule`` property cell.  The multi-arm pairing moved to the three-arm
scenario of :mod:`tests.studies.canonical_known_mechanism_drtmle`, whose ``guard=()`` fit is
the plain TMLE at the declared mechanism.  The learned-rule cell was dropped:
``test_a_learned_rule_fit_divides_by_the_known_mechanism`` makes the known fit equal to a fit
whose learner returns ``g0``, and the shipped learned-rule studies cover a correct parametric
mechanism.
""",
        ),
        (
            """    "pairing": (
        "att and atc are paired at the correct outcome regression only: R tmle trims, "
        "recalibrates g1W and fluctuates it for the ATT and the ATC, a construction "
        "asymptotically equivalent to the known-mechanism ATT only when Qbar is correct"
    ),
}
""",
            """    "pairing": (
        "att and atc are paired at the correct outcome regression only: R tmle trims, "
        "recalibrates g1W and fluctuates it for the ATT and the ATC, a construction "
        "asymptotically equivalent to the known-mechanism ATT only when Qbar is correct"
    ),
    "rejected_candidates": (
        "tmle3 LF_known multi-arm pairing: moved to the three-arm drtmle scenario at guard=(); "
        "known_g__learned_rule cell: the unit test makes the known fit equal to a learner that "
        "returns g0, and the shipped learned-rule studies cover a correct parametric g"
    ),
}
""",
        ),
    ],
)

edit(
    "tests/studies/canonical_known_node_mechanisms.py",
    [
        (
            """and their contrast.  The two scenarios read the same samples.
""",
            """and their contrast.  The two scenarios read the same samples.

**The targeting witness.**  At ``smart_q_wrong`` each implementation's mean
``|estimate - initial|`` of the contrast must clear :data:`TARGETING_WITNESS_FLOOR`.  The
wrong regressions omit ``L1``, and a 20-replicate smoke run moved the contrast by about
0.003 on average, so the floor is 0.001.

**Rejected candidates.**  The plan named an ``ltmleMSM`` pairing with a three-dimensional
``gform``.  It was dropped: the ``msm`` case of
``test_declared_factors_equal_learners_that_return_them`` makes a known working-model fit
equal to a fit whose learners return the declared factors, which reduces it to the shipped
MSM evidence.
""",
        ),
        (
            """        "variance.method = 'ic', gbounds = c(1e-8, 1), SL.library = 'glm')"
    ),
}
""",
            """        "variance.method = 'ic', gbounds = c(1e-8, 1), SL.library = 'glm')"
    ),
    "rejected_candidates": (
        "ltmleMSM pairing with a 3-D gform: the msm case of the unit test makes the known fit "
        "equal to learners that return the declared factors"
    ),
    "targeting_witness_floor": 0.001,
}
""",
        ),
        (
            """CONTRAST_NAMES = ("ate_regimen[always vs never]",)
""",
            """CONTRAST_NAMES = ("ate_regimen[always vs never]",)
#: The floor of each implementation's mean ``|estimate - initial|`` of the contrast at
#: ``smart_q_wrong``.  A 20-replicate smoke run gave about 0.003.
TARGETING_WITNESS_FLOOR = 0.001
""",
        ),
    ],
    append='''

def targeting_displacement(rows: pd.DataFrame) -> dict[str, float]:
    """Mean ``|estimate - initial_estimate|`` of the contrast at ``smart_q_wrong``.

    The nonzero-targeting witness of ``docs/development/method-benchmarking.md``: each value
    must clear :data:`TARGETING_WITNESS_FLOOR`.
    """
    selected = rows.loc[(rows["scenario"] == Q_WRONG) & (rows["estimand"] == CONTRAST_NAMES[0])]
    return {
        str(name): float(np.mean(np.abs(group["estimate"] - group["initial_estimate"])))
        for name, group in selected.groupby("implementation")
    }
''',
)
print("ok")
