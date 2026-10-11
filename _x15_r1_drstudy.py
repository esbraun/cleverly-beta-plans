from pathlib import Path

ROOT = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x15")


def edit(rel: str, pairs: list[tuple[str, str]]) -> None:
    path = ROOT / rel
    text = path.read_bytes().decode("utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (rel, old[:70])
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))


edit(
    "tests/studies/canonical_known_mechanism_drtmle.py",
    [
        (
            """**The scenarios** are the four guards, ``guard_none``, ``guard_q``, ``guard_g`` and
``guard_qg``, each reporting ``ey0``, ``ey1`` and ``ate`` with the wrong outcome regression of
:mod:`tests.studies.known_mechanism_law`.  All four read the same samples.
""",
            """**The scenarios** are the four guards, ``guard_none``, ``guard_q``, ``guard_g`` and
``guard_qg``, each reporting ``ey0``, ``ey1`` and ``ate`` with the wrong outcome regression of
:mod:`tests.studies.known_mechanism_law`.  All four read the same samples.  A fifth,
``three_arm_guard_none``, fits the three-arm law at ``guard=()`` and reports each arm mean
and each contrast against arm 0.  At ``guard=()`` the fit is the plain TMLE at the declared
mechanism, so this scenario is the external comparator of the multi-arm known path.  R
``drtmle`` takes the three levels in ``a_0`` with one ``gn`` per level, as
``canonical_multi_arm_mar_drtmle`` does.

**The targeting witness.**  Each implementation's mean ``|estimate - initial|`` of the
contrast must clear :data:`TARGETING_WITNESS_FLOOR` in every scenario, so the pairing
compares two targeting steps that moved, not two plug-ins.

**Rejected candidates.**  The plan named a ``tmle3`` ``LF_known`` multi-arm pairing.  It was
replaced by the three-arm ``drtmle`` scenario above, which needs no new image and reaches the
same estimator.
""",
        ),
        (
            """OWNER = "guard_qg"
MAX_OUTER = 100
""",
            """OWNER = "guard_qg"
#: The three-arm scenario and its guard: the plain TMLE at the declared mechanism.
THREE_ARM = "three_arm_guard_none"
THREE_ARM_ESTIMANDS = ("ey[0.0]", "ey[1.0]", "ey[2.0]", "ate[1.0 vs 0.0]", "ate[2.0 vs 0.0]")
#: Scenario -> (guard, arm count).
SCENARIOS: dict[str, tuple[tuple[str, ...], int]] = {
    **{scenario: (guard, 2) for scenario, guard in GUARDS.items()},
    THREE_ARM: ((), 3),
}
MAX_OUTER = 100
#: The floor of each implementation's mean ``|estimate - initial|`` of the contrast, in
#: every scenario.  The wrong outcome regression omits ``W2``, so the plug-in is biased by
#: about 0.079 and a targeting step that moved clears 0.005 with a wide margin.
TARGETING_WITNESS_FLOOR = 0.005
""",
        ),
        (
            """    scenarios=dict.fromkeys(GUARDS, ESTIMANDS),
""",
            """    scenarios={**dict.fromkeys(GUARDS, ESTIMANDS), THREE_ARM: THREE_ARM_ESTIMANDS},
""",
        ),
        (
            """        "reduction = 'univariate', maxIter = 100, tolIC = 1e-8, tolg = 0.1, cvFolds = 1); Qn is "
        "this package's initial outcome regression"
    ),
}
""",
            """        "reduction = 'univariate', maxIter = 100, tolIC = 1e-8, tolg = 0.1, cvFolds = 1); Qn is "
        "this package's initial outcome regression; the three-arm scenario passes a_0 = 0:2 "
        "and one Qn and gn per level"
    ),
    "rejected_candidates": (
        "tmle3 LF_known multi-arm pairing: replaced by the three-arm drtmle scenario at "
        "guard=(), which is the plain TMLE at the declared mechanism and needs no new image"
    ),
    "targeting_witness_floor": TARGETING_WITNESS_FLOOR,
}
""",
        ),
        (
            """def fit_cleverly(frame: pd.DataFrame, guard: tuple[str, ...], *, outcome: str = "wrong") -> Any:
    \"\"\"Fit this study's DR-TMLE at one guard on one sample.\"\"\"
    return (
        DRTMLE(
            guard=guard,
            reduction="univariate",
            outcome_learner=OutcomeGLM(outcome, 2),""",
            """def fit_cleverly(
    frame: pd.DataFrame, guard: tuple[str, ...], *, outcome: str = "wrong", arms: int = 2
) -> Any:
    \"\"\"Fit this study's DR-TMLE at one guard on one sample.\"\"\"
    return (
        DRTMLE(
            guard=guard,
            reduction="univariate",
            outcome_learner=OutcomeGLM(outcome, arms),""",
        ),
        (
            """            cross_fit=False,
            estimands=ESTIMANDS,
            simultaneous=False,
            g_bounds=G_BOUNDS,""",
            """            cross_fit=False,
            estimands=ESTIMANDS if arms == 2 else ("ey", "ate"),
            simultaneous=False,
            g_bounds=G_BOUNDS,""",
        ),
        (
            """            treatment_probabilities=PROBABILITIES[2],
        )
        .single()
    )


def draw_from_seed(scenario: str, n: int, seed: int) -> tuple[pd.DataFrame, dict[str, float]]:
    if scenario not in GUARDS:
        raise KeyError(scenario)
    truth = law.truth(2)
    return law.sample(n, seed), {name: truth[name] for name in ESTIMANDS}
""",
            """            treatment_probabilities=PROBABILITIES[arms],
        )
        .single()
    )


def draw_from_seed(scenario: str, n: int, seed: int) -> tuple[pd.DataFrame, dict[str, float]]:
    if scenario not in SCENARIOS:
        raise KeyError(scenario)
    arms = SCENARIOS[scenario][1]
    truth = law.truth(arms)
    return law.sample(n, seed, arms=arms), {name: truth[name] for name in STUDY.scenarios[scenario]}
""",
        ),
        (
            """        replicate=replicate,
        estimands=ESTIMANDS,
        initials=initial_estimates(result, ESTIMANDS),
    )
""",
            """        replicate=replicate,
        estimands=STUDY.scenarios[scenario],
        initials=initial_estimates(result, STUDY.scenarios[scenario]),
    )
""",
        ),
        (
            """    frame, truth = draw_scenario(scenario, n, replicate)
    result = fit_cleverly(frame, GUARDS[scenario])
    sample = frame.loc[:, ["W1", "W2", "W3", "A", "Y"]].copy()
    sample["qn0"] = np.asarray(result.nuisance.outcome.arms[0.0], dtype=float)
    sample["qn1"] = np.asarray(result.nuisance.outcome.arms[1.0], dtype=float)
    sample["gn1"] = frame["p1"].to_numpy(dtype=float)
""",
            """    frame, truth = draw_scenario(scenario, n, replicate)
    guard, arms = SCENARIOS[scenario]
    result = fit_cleverly(frame, guard, arms=arms)
    sample = frame.loc[:, ["W1", "W2", "W3", "A", "Y"]].copy()
    for code in range(3):
        sample[f"qn{code}"] = (
            np.asarray(result.nuisance.outcome.arms[float(code)], dtype=float)
            if code < arms
            else np.nan
        )
    for code in range(3):
        sample[f"gn{code}"] = frame[f"p{code}"].to_numpy(dtype=float) if code < arms else np.nan
""",
        ),
        (
            """        [((scenario, replicate, n),) for scenario in GUARDS for replicate in range(replicates)],""",
            """        [((scenario, replicate, n),) for scenario in SCENARIOS for replicate in range(replicates)],""",
        ),
    ],
)

path = ROOT / "tests/studies/canonical_known_mechanism_drtmle.py"
text = path.read_bytes().decode("utf-8")
text += '''

def targeting_displacement(rows: pd.DataFrame) -> dict[str, float]:
    """Mean ``|estimate - initial_estimate|`` of the contrast, by implementation and scenario.

    The nonzero-targeting witness of ``docs/development/method-benchmarking.md``: each value
    must clear :data:`TARGETING_WITNESS_FLOOR`.  The contrast is ``ate`` at two arms and
    ``ate[1.0 vs 0.0]`` at three.
    """
    contrast = {scenario: "ate" for scenario in GUARDS} | {THREE_ARM: "ate[1.0 vs 0.0]"}
    out: dict[str, float] = {}
    for (implementation, scenario), group in rows.groupby(["implementation", "scenario"]):
        selected = group.loc[group["estimand"] == contrast[str(scenario)]]
        out[f"{implementation} {scenario}"] = float(
            np.mean(np.abs(selected["estimate"] - selected["initial_estimate"]))
        )
    return out
'''
path.write_bytes(text.encode("utf-8"))
print("ok")
