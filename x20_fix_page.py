from pathlib import Path

root = Path("C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x20")


def edit(rel: str, old: str, new: str) -> None:
    p = root / rel
    s = p.read_text(encoding="utf-8")
    assert s.count(old) == 1, (rel, old[:70])
    p.write_text(s.replace(old, new), encoding="utf-8", newline="\n")


edit(
    "tests/studies/canonical_full_refit_bootstrap.py",
    '''    "3. A red longitudinal bootstrap cell sets LONGITUDINAL_BOOTSTRAP_INFERENTIAL to False, so "
    "the percentile interval ships as a diagnostic named through bootstrap_column, with owner "
    "X20-bootstrap.",''',
    '''    "3. The longitudinal bootstrap is licensed per design kind. A kind enters "
    "LICENSED_BOOTSTRAP_DESIGNS only when every bootstrap cell of that kind is green. A red cell "
    "keeps its own kind a diagnostic, named through bootstrap_column, with owner X20-bootstrap, "
    "and moves no other kind. The kinds measured are end_of_study/in_sample, "
    "end_of_study/cross_fit, end_of_study/cluster and survival/in_sample.",''',
)
edit(
    "tests/unit/test_full_refit_bootstrap_cell_design.py",
    '    assert "LONGITUDINAL_BOOTSTRAP_INFERENTIAL" in policy\n',
    '    assert "LICENSED_BOOTSTRAP_DESIGNS" in policy\n',
)
edit(
    "tests/studies/evidence/descriptions.py",
    '''    "rr_regimen": "log risk ratio between the plans",
    "or_regimen": "log odds ratio between the plans",''',
    '''    "rr_regimen": "risk ratio, with inference on the log scale, between the plans",
    "or_regimen": "odds ratio, with inference on the log scale, between the plans",''',
)
page = "docs/technical-reference/method-evidence/full-refit-bootstrap-and-derived-contrasts.md"
edit(
    page,
    "| bootstrap | 400 full-refit replicates per study replicate, two-sided percentile interval, `n_jobs=1` inside each fit |",
    "| bootstrap | 200 full-refit replicates per study replicate. Each cell reads the shipped `estimate.bootstrap.ci` and `estimate.bootstrap.std_error`, and the RMST cell reads `result.rmst(...).bootstrap`. Each fit runs with `n_jobs=1` |",
)
edit(
    page,
    "| verdicts | every cell is an `interval_calibration` cell under the shared margins.",
    "| replications | 4,000 per property cell, chosen before the run so that a cell whose reported standard error is 2% short passes the calibration rule with probability of at least 0.95 (`calibration_pass_probability`). At 1,000 that probability is about 0.3 |\n"
    "| verdicts | every cell is an `interval_calibration` cell under the shared margins.",
)
edit(
    page,
    """| log risk and odds ratio, end of study | end of study | 1 | 2,000 | 2,400 |
| log risk ratio and log survival ratio at t = 4, RMST and RMST contrast up to t = 5 | four-node survival | 1 | 2,000 | 2,400 |
| RMST and RMST contrast up to t = 5 | four-node survival | 5 | 2,000 | 1,200 |
| bootstrap of the always mean and the contrast | end of study | 1 and 5 | 1,000 | 1,000 each |
| bootstrap of the risks at t = 2 and 4 and the RMST | four-node survival | 1 | 1,000 | 1,000 |
| cluster bootstrap of the always mean and the contrast | clustered | 1 | 1,500 | 1,000 |
| bootstrap of the point ATE | point | 1 | 1,000 | 1,000 |""",
    """| log risk and odds ratio, end of study | end of study | 1 | 2,000 | 4,000 |
| log risk ratio and log survival ratio at t = 4, RMST and RMST contrast up to t = 5 | four-node survival | 1 | 2,000 | 4,000 |
| RMST and RMST contrast up to t = 5 | four-node survival | 5 | 2,000 | 4,000 |
| bootstrap of the always mean and the contrast | end of study | 1 and 5 | 1,000 | 4,000 each |
| bootstrap of the risks at t = 2 and 4 and the RMST | four-node survival | 1 | 1,000 | 4,000 |
| cluster bootstrap of the always mean and the contrast | clustered | 1 | 1,500 | 4,000 |
| bootstrap of the point ATE | point | 1 | 1,000 | 4,000 |

The end-of-study ratios appear twice. The primary table measures bias and coverage against the
shared floor at 1,000 replications. The property cells measure calibration at 4,000. The grid row
cites the property cells for the calibration claim.""",
)
edit(
    page,
    "| 3 | a red longitudinal bootstrap cell | `LONGITUDINAL_BOOTSTRAP_INFERENTIAL` becomes `False`, so the percentile interval ships as a diagnostic, with owner `X20-bootstrap` |",
    "| 3 | a longitudinal bootstrap cell | a design kind enters `LICENSED_BOOTSTRAP_DESIGNS` only when all its bootstrap cells are green. A red cell keeps its own kind a diagnostic, with owner `X20-bootstrap`, and moves no other kind |",
)
edit(
    page,
    "| one size per cell | each bootstrap cell runs at one $n$. The percentile interval is not licensed at other sizes |",
    "| one size per cell | each bootstrap cell runs at one $n$. A licensed kind is licensed by design, and the study does not measure it at other sizes |\n"
    "| unmeasured compositions | a working model, competing risks, weights, a dynamic rule, a Gaussian outcome and a cross-fitted survival fit have no licensed kind, so their bootstrap prints as a diagnostic |",
)
print("ok")
