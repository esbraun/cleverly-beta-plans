# X335 review of the finished change

**Verdict: the rule and the library code stand. The study is not yet built as a registered study.** Code: 0 blockers, 0 majors, 3 minors, all fixed. Study: 0 blockers, 1 major (open), 3 minors, fixed.

Read at cleverly-tmle `288f1206` (main `15be3f69` merged in), against [plan.md](plan.md) rev 5. The findings were formed before the row's earlier reviews were opened.

## Verified, no finding

- **The term.** An implementation written from the formula of plan section 2 alone (own Q-learning, recursion, mechanism and curve) gives the package's added term on five laws of its own: two and three nodes, 4, 5 and 7 folds, a rare arm, a continuous outcome of range 3 and 10, a binding bound of .05 and .15, and a trim at .9. The largest gap in any fold move is 1.1e-10, where the moves are .015 to .28. Script: `evidence-review/own_term.py`.
- **Tests that fail when the rule is wrong.** Five of six planted faults failed a test: targeted in place of untargeted regressions, the fit's mechanism in the pair, training outside one fold only, a fold's own rules in the pair, and no trim. The sixth is finding 1.
- **Fits outside the change.** Static plans in sample and at 4 folds, SDR, a trimmed fit, repeated splits, a learned point rule and `fold_covariance=False` give the same estimate, plug-in SE and interval bit for bit as `15be3f69`.
- **Second paths.** One and two workers give one SE and the same learner report. A saved and loaded fit with a failed pair keeps its label and its `no_fold_covariance`. A trimmed fit withholds its interval and holds the term in `plugin_std_error`. The bootstrap, repeats and the truncation curve still refuse. A learned regimen has no fast bootstrap, no replay and no second fit.
- **The merges with main.** The omission ratio and reach (X340) read the curve, not the longer SE. That is right: they compare parts of one curve, and the curve is the smaller denominator, so a fit is withheld exactly when it was before. The outcome limit of X337 acts in targeting only. The pair fits have no targeting, and the fold's own part reads the untargeted prediction before the limit, so both sides of a move are on one footing. The order in `_with_score_verdict` changes no label, because a fit without a support row takes no floor or separation condition.
- **The control that learns rules on the validation rows.** It breaks the independence that the term needs, so its SE may grow. The test keeps the old limit of two curve SEs, checks the default fit against its curve and C, and lowers nothing.
- **Truths of the study.** The value of the fit's own rules by simulation (20 million draws) and by the harness: U2 .443151 and .443115, U5 .525745 and .525702, R1 .437132 and .437092, S1 .449856 and .449819. The gap is .15% of an SE.

## The open question of the build report

Provenance gets no new field. `result.config.regimens` holds the declaration, tells the two settings apart, and is saved with the result. A learned point rule records its own option the same way. Plan 3.5 is met by the config.

## Findings

| # | severity | finding | state |
| --- | --- | --- | --- |
| 1 | minor, code | No test failed when a pair's fit ignored `g_bounds`. The code is right | `test_longhand[clipped]`, with the bound binding. It fails on the planted fault |
| 2 | minor, docs | `evidence.md` had a sentence that said the learning step requires nonregularity | corrected |
| 3 | minor, docs | `longitudinal-plans.md` no longer read the printed interval and rule shares of its own example | restored with the new interval, .730 to .815 |
| 4 | **major, study** | The study cannot be registered as built. `learned_regimen_fold_covariance.py` holds a `StudyRecord` and the reading of the gates, but no primary phase, property phase, `regenerate.py`, manifest or design test, and it stands outside the registry. The build report says so | open: one repair run |
| 5 | minor, study | The sizing driver doubled a cell's size for as long as the chance rose at all, with no upper end, and could only double | sizes now go up in steps of 1,000 to the smallest that reaches the share, and stop at 64,000. Tested |
| 6 | minor, study | A reported cell (S1 to S7) could read "wait" when fits lost their interval. The plan reports these cells | they read "reported". Tested |
| 7 | minor, study | The driver ran one draw at a time, so R1's pilot alone took 16 hours | `--jobs`, in chunks that a stopped run resumes |

The fixes change no library code, number, label, gate or seed.

## The study's design

The laws, gates, bands and the red-cell table match plan section 5. The 15 gated cells split a miss of .10 evenly in the sizing pilot, which is stricter than their sum. Each control reaches its limit from the pilots: N1 covers about .88 with an upper end near .90 against .92. The sizing pilot may run.

CPU time a draw here: 1.8 s at two nodes and 10 folds, 5.1 to 5.8 s at three nodes, .5 s at 5 folds. The pilot needs about 76 CPU-hours, against 104 in the plan.
