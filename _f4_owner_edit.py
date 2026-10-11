from pathlib import Path


def rep(path, old, new):
    p = Path(path)
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (path, old)
    p.write_text(s.replace(old, new), encoding="utf-8", newline="\n")


rep(
    "tests/studies/evidence/red_cells.py",
    '''    # The two longitudinal bootstrap kinds the X20 study measured red.''',
    '''    # The calibration draws of the multi-arm missing-outcome DR-TMLE study, and the band read
    # off the same fits.  ``tests/unit/test_band_shortfall_reading.py`` rebuilds the reading.
    "F4-calibration-draws": _keys(
        "multi-arm-mar-drtmle",
        "property",
        "interval_calibration/ate__correctly_specified",
        "simultaneous_coverage/arms__simultaneous_band",
    ),
    # The two longitudinal bootstrap kinds the X20 study measured red.''',
)

rep(
    "docs/roadmap.md",
    "| `X20-bootstrap` | the `interval_calibration` cells",
    "| `F4-calibration-draws` | the `interval_calibration/ate__correctly_specified` and "
    "`simultaneous_coverage/arms__simultaneous_band` cells of `multi-arm-mar-drtmle`, which read "
    "one set of 2,400 fits | reading `finite-sample, one draw set`. The SE-ratio interval ends at "
    "0.9294 against a floor of 0.93, and the joint-coverage interval at 0.9196 against 0.92. "
    "The calibration fits have an empirical SD 1.037 times their mean standard error. The same "
    "configuration gives 0.997 at `n_2000` and 0.989 at `l3_ate_low__both_correct`, on "
    "independent draws. `simultaneous=True` changes no estimate and no standard error. The band "
    "critical value averages 2.500 against the oracle 2.508, and the oracle band covers 0.9342 "
    "against the package's 0.9338, so the band construction explains none of the shortfall "
    "([`tests/unit/test_band_shortfall_reading.py`](https://github.com/esbraun/cleverly-tmle/blob/main/tests/unit/test_band_shortfall_reading.py)). "
    "No defect was found in the K-arm code. The owner closes when a re-declared cell, with its "
    "budget declared before its run, passes. Until then both cells stay published red under "
    "`reporting` |\n"
    "| `X20-bootstrap` | the `interval_calibration` cells",
)

rep(
    "tests/unit/test_band_shortfall_reading.py",
    '''    "cde_z0": ("default_bands", lambda: _shape("cde_z0"), 2.331, 2.312, 0.9171, 0.9200),
}''',
    '''    "cde_z0": ("default_bands", lambda: _shape("cde_z0"), 2.331, 2.312, 0.9171, 0.9200),
    "arms": (
        "drtmle_mar_multi_arm",
        lambda: _exact("multi-arm-mar-drtmle/arms", 2400),
        2.508,
        2.500,
        0.9338,
        0.9342,
    ),
}''',
)

Path("tests/unit/test_band_shortfall_reading.py").write_text(
    Path("tests/unit/test_band_shortfall_reading.py").read_text(encoding="utf-8")
    + '''

def test_the_multi_arm_missing_outcome_calibration_draws() -> None:
    """The ``F4-calibration-draws`` reading: one draw set spreads wider than its siblings.

    The calibration cell and the band read the same 2,400 fits. Their empirical spread is 1.037
    times the mean standard error, while two independent cells of the same configuration and
    size sit at 0.997 and 0.989, with the same mean standard error.
    """
    rows = pd.read_csv(
        ROOT / "tests" / "canonical" / "drtmle_mar_multi_arm" / "property-replicates.csv.gz",
        float_precision="round_trip",
    )
    ratios = {}
    for cell in ("ate__correctly_specified", "n_2000", "l3_ate_low__both_correct"):
        selected = rows.loc[rows["cell"] == cell]
        ratios[cell] = round(
            float(selected["estimate"].std(ddof=1) / selected["std_error"].mean()), 3
        )
        assert round(float(selected["std_error"].mean()), 4) == 0.0377
    assert ratios == {
        "ate__correctly_specified": 1.037,
        "n_2000": 0.997,
        "l3_ate_low__both_correct": 0.989,
    }
''',
    encoding="utf-8",
    newline="\n",
)
