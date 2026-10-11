from pathlib import Path

p = Path("tests/studies/evidence/descriptions.py")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)


rep(
    '''    "cleverly-multi-arm-drtmle": "`cleverly` multi-arm DR-TMLE",
''',
    '''    "cleverly-multi-arm-drtmle": "`cleverly` multi-arm DR-TMLE",
    "cleverly-multi-arm-mar-drtmle": "`cleverly` randomized multi-arm missing-outcome DR-TMLE",
''',
)
rep(
    '''    "drtmle-r-multi-arm": "R `drtmle` multi-arm extension",
''',
    '''    "drtmle-r-multi-arm": "R `drtmle` multi-arm extension",
    "drtmle-r-multi-arm-mar": (
        "R `drtmle` at three arms with a joint treatment-response mechanism"
    ),
''',
)
rep(
    '''    "binary_mar_randomized": "binary-outcome randomized law with MAR outcomes",
''',
    '''    "binary_mar_randomized": "binary-outcome randomized law with MAR outcomes",
    "three_arm_mar_randomized": (
        "L3: three-arm binary-outcome law with MAR outcomes and known W-stratified assignment"
    ),
''',
)
rep(
    '''    ("type_i_error", "target_null"): (''',
    '''    ("type_i_error", "randomized_sharp_null"): (
        "a randomized law whose two compared arms share one outcome regression, so the "
        "contrast is exactly zero",
        "one-sided rejection bound stays under the declared type-I ceiling, and coverage clears "
        "the floor",
    ),
    ("type_i_error", "target_null"): (''',
)
rep(
    '''    ("power", "alternative"): (''',
    '''    ("power", "randomized_alternative"): (
        "the same test applied to the randomized law's own nonzero contrast",
        "rejection lower bound clears the minimum power",
    ),
    ("power", "alternative"): (''',
)
rep(
    '''    for family in ("interval_calibration",)
    for arm in ("att_lower", "att_upper")
}
''',
    '''    for family in ("interval_calibration",)
    for arm in ("att_lower", "att_upper")
}
ARM_CELLS.update(
    {
        ("corrected_mar_inference", arm, "both_wrong"): (
            "the outcome regression and observation mechanism are both misspecified",
            "bias interval must fall entirely outside the margin, and its distance from zero "
            "must clear the declared floor",
        )
        for arm in ("l3_ate_low", "l3_ate_mid")
    }
)
''',
)
p.write_text(s, encoding="utf-8", newline="\n")
