from pathlib import Path

p = Path("tests/studies/multi_arm_mar_drtmle_properties.py")
s = p.read_text(encoding="utf-8")


def rep(old, new):
    global s
    assert s.count(old) == 1, old
    s = s.replace(old, new)


rep(
    '''The simultaneous-band cells read the shared joint-coverage helper of
``tests/studies/evidence/simultaneous.py``. They are added when that module is on the branch.
"""''',
    '''The ``simultaneous_coverage`` family measures the default band at three arms. This study is
the only evidence for the K-arm band: ``default-simultaneous-bands`` measures the binary
missing-outcome DR-TMLE band alone. Declared before any run:

* the cells read the interval-calibration fits themselves. Each requests all nine estimands
  with ``simultaneous=True`` and the defaults (1000 rademacher draws, ``random_state=0``), and
  the calibration row reads ``ate[low vs high]`` of the same fit;
* the band cell ``arms__simultaneous_band`` passes when its 99% joint-coverage interval lies
  inside ``[0.92, 0.98]``. Its control ``arms__pointwise_joint_control`` passes when the 99%
  upper endpoint of joint pointwise coverage is below 0.95;
* the design, from the exact inference-scale covariance of L3
  (``tests/unit/test_simultaneous_cell_design.py``): asymptotic pointwise joint coverage
  ``p0 = 0.8223``, oracle band critical value 2.508, and control power 1.0 at 2,400
  replications.
"""''',
)
rep(
    '''    finish,
    robustness_verdicts,
)
''',
    '''    finish,
    robustness_verdicts,
    simultaneous_coverage_verdicts,
)
from tests.studies.evidence.simultaneous import joint_coverage_rows
''',
)
rep(
    '''def _fit(frame: pd.DataFrame, configuration: str, *, law: laws.Law = LAW) -> Any:
    return fit_cleverly(frame, law=law, simultaneous=False, **_tables(configuration))
''',
    '''#: The joint cell's label. Its two cells read the calibration fits.
JOINT_LABEL = "arms"


def _fit(
    frame: pd.DataFrame, configuration: str, *, law: laws.Law = LAW, simultaneous: bool = False
) -> Any:
    return fit_cleverly(frame, law=law, simultaneous=simultaneous, **_tables(configuration))
''',
)
rep(
    '''    frame = laws.sample(LAW, n, seed)
    result = _fit(frame, configuration)
    if property_name == "corrected_mar_inference":''',
    '''    frame = laws.sample(LAW, n, seed)
    if property_name == "interval_calibration":
        result = _fit(frame, configuration, simultaneous=True)
        return [
            _row(property_name, cell, "positive", replicate, n, requested, TRUTHS[TARGET], result[TARGET]),
            *joint_coverage_rows(
                result,
                TRUTHS,
                ESTIMANDS,
                label=JOINT_LABEL,
                replicate=replicate,
                n=n,
                requested=requested,
                pointwise_critical=CRITICAL,
            ),
        ]
    result = _fit(frame, configuration)
    if property_name == "corrected_mar_inference":''',
)
rep(
    '''    calibration_verdicts(summary, margins=STUDY.margins, efficiency_band=EFFICIENCY_RATIO_BAND)
''',
    '''    calibration_verdicts(summary, margins=STUDY.margins, efficiency_band=EFFICIENCY_RATIO_BAND)
    simultaneous_coverage_verdicts(summary, margins=STUDY.margins)
''',
)
rep(
    "from tests.studies.canonical_multi_arm_mar_drtmle import LAW, STUDY, fit_cleverly\n",
    "from tests.studies.canonical_multi_arm_mar_drtmle import ESTIMANDS, LAW, STUDY, fit_cleverly\n",
)
p.write_text(s, encoding="utf-8", newline="\n")

p = Path("tests/studies/canonical_multi_arm_mar_drtmle.py")
s = p.read_text(encoding="utf-8")
rep(
    '''        "tests/studies/evidence/seeds.py",
    ),
    runner_module="tests.studies.canonical_multi_arm_mar_drtmle",''',
    '''        "tests/studies/evidence/seeds.py",
        "tests/studies/evidence/simultaneous.py",
    ),
    runner_module="tests.studies.canonical_multi_arm_mar_drtmle",''',
)
rep(
    '''        "correction_necessity": (
            "five_reduction_cycle__closed_score",
            "five_reduction_cycle__initial_score_control",
        ),
    },
)''',
    '''        "correction_necessity": (
            "five_reduction_cycle__closed_score",
            "five_reduction_cycle__initial_score_control",
        ),
        "simultaneous_coverage": ("arms__simultaneous_band", "arms__pointwise_joint_control"),
    },
)''',
)
p.write_text(s, encoding="utf-8", newline="\n")

p = Path("tests/unit/test_simultaneous_cell_design.py")
s = p.read_text(encoding="utf-8")
rep(
    '''from tests.studies import (
    default_band_properties,
    ltmle_competing_properties,
    ltmle_properties,
    ltmle_survival_properties,
    multi_arm_tmle_properties,
    stratified_law,
    stratified_tmle_properties,
)''',
    '''from tests.studies import (
    default_band_properties,
    ltmle_competing_properties,
    ltmle_properties,
    ltmle_survival_properties,
    multi_arm_mar_drtmle_properties,
    multi_arm_tmle_properties,
    stratified_law,
    stratified_tmle_properties,
)
from tests.studies import mar_arm_indexed_laws as arm_indexed_laws''',
)
rep(
    '''def _exact(module: object, names: tuple[str, ...]) -> np.ndarray:''',
    '''def _from_covariance(covariance: np.ndarray) -> np.ndarray:
    sd = np.sqrt(np.diag(covariance))
    return np.asarray(covariance / np.outer(sd, sd), dtype=float)


def _exact(module: object, names: tuple[str, ...]) -> np.ndarray:''',
)
rep(
    '''        stratified_tmle_properties.CROSSFIT_REPLICATES,
        (0.6609, 2.778),
    ),
}''',
    '''        stratified_tmle_properties.CROSSFIT_REPLICATES,
        (0.6609, 2.778),
    ),
    # The nine names of L3 on the inference scale (log for rr and or), from the exact
    # efficient influence covariance of the law.
    "multi-arm-mar-drtmle/arms": (
        _from_covariance(
            arm_indexed_laws.influence_covariance(multi_arm_mar_drtmle_properties.LAW)
        ),
        multi_arm_mar_drtmle_properties.CALIBRATION_REPLICATES,
        (0.8223, 2.508),
    ),
}''',
)
p.write_text(s, encoding="utf-8", newline="\n")

p = Path("tests/studies/evidence/registry.py")
s = p.read_text(encoding="utf-8")
p.write_text(s, encoding="utf-8", newline="\n")
