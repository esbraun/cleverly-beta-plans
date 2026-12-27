# X341 independent review, repeat

**Blocker — no finding.**

**Major — no finding.** I found no isotonic fit that retained an omitted-variable limit license incorrectly.

**Minor 1 — Isotonic calibration disappears inside a search.**  
`src/cleverly/_design_width.py:652–661`

- **Input** — `GridSearchCV(CalibratedClassifierCV(LogisticRegression(), method="isotonic"), {"estimator__C": [1.]}, cv=2)`, with either ensemble setting.
- **Output** — `(inf, False)`, empty `uncounted_models`, and the generic `uncounted` cause where applicable. The infinite width independently prevents licensing. The same missing flag occurs with the default calibrator estimator and a pipeline preceding a calibrated network.
- **Confidence** — High. Reproduced with fitted models and the response/intermediate model checks.
- **Smallest fix** — Preserve the existing width calculation. Compute the isotonic flag before the early returns and propagate it through searches when every permitted setting retains isotonic calibration. Add regression cases for both ensemble settings.

**Minor 2 — Uncalibrated fits print different explanations.**  
`src/cleverly/validation/_interpretation.py:3147–3148,4410–4411`  
`tests/unit/test_crowded_fits_registry.py:507–511`

- **Input** — An uncalibrated random forest treatment model, or a boosted outcome model in a tilt.
- **Output** — The explanation now includes “isotonic calibration”. The label is unchanged. The revised tilt test explicitly requires this unrelated wording change.
- **Confidence** — High. Reproduced against both commits.
- **Smallest fix** — Restore the previous generic example lists. If an isotonic-specific explanation is required, select it only for fits containing isotonic calibration.

### Verification

The direct logistic, pipeline and Super Learner cases preserved their recorded widths. Sigmoid and temperature calibration matched the base in the comparison matrix. Both ensemble settings produced the intended exclusions across all 33 capped registry rows when supplied the isotonic flag.

The GLM wrapper returned `(inf, True)` as expected. Actual fitting failed on both commits because scikit-learn 1.8.0 rejected GLM as a classifier. End-to-end GLM verification therefore remains incomplete.

| Test run | Passed | Failed |
|---|---:|---:|
| Reviewed commit | 416 | 31 |
| Base with revised tests | 410 | 37 |

All 31 shared failures came from canonical CSV files excluded by the requested sparse checkout. The six additional failures without the fix comprised four isotonic model checks, one public omitted-variable limit check and one wording assertion.

### Commit and commands

Reviewed `c176e42c14bb7e28c2d2535f90e898bc165433a6` against `deaf705522d0dfec9a4acdcd13e250027bbdd82b`.

[Full shell command transcript, including Python probes and dependency installation](sandbox:/dev/shm/commands.txt) — repository owner redacted.

Tools used — `functions.exec`, `exec_command`, `write_stdin`, one Bash session, Git, Python, pip, pytest, `cat`, `printf`, `wc`, `head`, `tail`, `nl`, `sed`, `grep`, `cp`, `ls`, `df`, `ps`, `diff`, `comm`, `sort`, `uniq`, and shell built-ins. No apps, connectors, or `gh`.