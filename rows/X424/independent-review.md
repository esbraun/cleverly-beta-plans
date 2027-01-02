**Verdict: the build is clear. One major, repaired in review; that commit needs its own reading before the study.** 0 blockers, 1 major (fixed), 2 minors.

Library: 12affa5e, repaired in `1896c2c5` on `claude/project-thread-xc31t1`. The study design is cleared, recorded in the commit after it.

## Verified, no finding

- **The rule.** [My own calculation](independent-plan-review/targeted.py) gives the library's PAF limits to 6e-14 on 170 fits in `extrap`, `few`, `ref_p2` and `refshift`: in sample, with 5 folds, and with a shrunk outcome model ([limits.py](evidence/review/limits.py)). In 25 of them the withdrawn formula gives other limits, so the check can tell the two apart.
- **Averaged folds.** For fits that average the folds' own estimates I counted over all prefixes, with unequal weights ([folds.py](evidence/review/folds.py)). All 120 fits agree to 5e-14, and 37 of them have a positive addition.
- **`observed_variance`** adds the same amount to both returns. That is right: without a tilt there is no separate exact part, and the largest of slope and change is paid once per arm.
- **Mutations.** The builder's twelve fail again on the repaired code. Four more of mine fail too: no compensation in the sums, a direction kept though one fold rejects it, an untouched fold left out of the average, and the guard at zero.
- **Tests.** 922 tests in the modules around the change pass, and the whole `static` tier (12,511). mypy, ruff and the docs check pass. CI runs the rest.
- **Study.** The module has the laws, truths, seeds and gates that I cleared with the plan. Smoke: 0.56 CPU-hours projected.
- **The four minors of the plan reading** are in: a law with continuous covariates, the limit without responders, `poor_overlap` in the docs, and the note for X413 on the standard error before the addition.

## M1 (major, fixed). The variance step is slow with rare events

`_risk_moves` and `_ratio_reach` looped over rows and cuts in Python. Seconds in the variance step of one fit, three covariates, complete outcomes ([speed.py](evidence/review/speed.py)):

| rows | events | before X424 | build | repaired |
| ---: | ---: | ---: | ---: | ---: |
| 20,000 | 8 | 0.1 | 2.8 | 0.3 |
| 100,000 | 9 | 0.7 | 13.7 | 1.5 |
| 100,000 | 5,219 | 0.6 | 1.1 | 1.2 |

Repeats multiply it, X426 would pay it for every ratio and X399 for every tilt. The repair does the same compensated sums over arrays and keeps the guard of eight rounding steps. Over 3,000 random inputs with folds, ties, tilts and near-poles both versions agree to 3e-16. `_risk_moves` now returns arrays instead of yielding candidates; names and arguments stay. Two tests are new.

## Minors

1. After the study, `evidence.md` and `policy-ratio-interval.md` must say what it measured. Today they say, rightly, that coverage remains to be measured.
2. The release note says limits "can now widen". Add that they can widen severalfold, and that a small group with both outcomes still gets no protection.

## The repairs, 2027-01-02

The reading of `1896c2c5` found two majors and one minor in my repair: a plain sum over folds can lose the answer when huge changes cancel, the arrays took too much memory with a million rows, and the study text named no source for its clearance. The builder repaired all three in `b4128695`.

**Clear.** I compared the repaired code with my own versions again, with blocks of three cuts to force the carry between blocks. 3,000 random inputs agree to 3e-16, 75 fits to 4e-14, and the averaged folds to 5e-14. 164 tests near the change pass. 100,000 rows with nine events take 2.0 s in the variance step (the loop: 13.7).

The study runs on `4a5594c1`: this repair with main merged in. The `static` tier passes there (12,513), and so do 309 tests near both changes.
