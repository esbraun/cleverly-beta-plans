# X427: independent review of plan rev 1

2027-01-01. **Verdict: amend, then implement.** Plan at `19fe50e6`. Code read and run at cleverly-tmle main `f53face3`, the plan's base.

**0 blockers, 1 major, 4 minors.** The rule is right and it is the smallest repair. It can ship **before X413** (see below). Scripts: [independent-plan-review/](independent-plan-review/README.md).

## The rule, checked apart

I wrote the rule of §2 into a scratch checkout ([patch](independent-plan-review/prototype.patch)) and compared a direct retarget with the fit, in interval, status, label and reason.

| check | result |
| --- | --- |
| inputs the plan does not name | 136 estimates, 0 differences: outcome in thousands with the bounds passed by hand, weights with zeros and clusters, three arms, no event among the treated, `alpha_sig=.1` with one-step targeting, fold targeting, `scaled_var`, CV-TMLE, a cap of one step, an unsolved score, strata, greedy C-TMLE |
| the plan's own probes | `truth.py`, `check.py` and `edges.py` rerun with the same numbers |
| other bounds | the corrected retarget equals a fresh fit at those bounds, also where the walk runs out of steps (4 of 4) |
| a second correction | `apply_leverage` raises, so a caller that corrects twice fails loudly |
| existing tests | of 1,151 selected tests in the 62 modules that call `retarget`, 4 fail (m1) |
| routes | right. The sweeps, the derived ratio, the omitted-variable bound and the bootstrap call the private methods and stay raw |
| studies | no rerun, agreed. Only the paired plain fit of `ctmle-derivative` moves, and no gate reads its standard error |

## Major

**M1. The repair makes one wrong `supported` label.** `_leveraged` passes `complete_design=True` when a single draw has targeted arm means (`estimators/tmle.py`, in the call of `with_arm_leverage`). For `CTMLE(strategy="derivative")` that flag is what turns the label to `supported`. It does not ask whether the derivative step ran. With the partner taken out of the nuisances, `retarget` runs a plain TMLE on the penalized propensity, and the registered evidence does not cover that. `derivative.py`:

| retarget | main | plan rev 1 | with the fix |
| --- | --- | --- | --- |
| the fit's nuisances | `experimental` | `supported`, equal to the fit | `supported`, equal to the fit |
| partner removed | `experimental`, .0845 to .1763 | **`supported`**, .0840 to .1768 | `experimental`, .0840 to .1768 |

It occurs on every such call, and the library's own study makes it (`canonical_ctmle_derivative.py:345`). *Fix, tried: the flag also needs `nuisances[0].treatment_partner is not None` when the strategy is `derivative`. 85 of the 86 tests of the two derivative modules pass with it. The one that fails is in m1, and fails for its own reason. Add the partner case as a test.*

## Minors

**m1. Name the four existing tests that pin the raw retarget.** They must change with the rule, and the plan lists none:
`test_oat_per_arm_support.py::test_a_retarget_at_binding_bounds_withholds_the_interval` and `::test_a_retarget_to_the_population_targets_reads_the_stack`, `test_oat_per_arm_crossfit_support.py::test_a_retarget_rereads_its_own_fold_record`, and `test_ctmle_derivative_support.py::test_only_the_completed_headline_and_equivalent_sweep_qualify`. The first three should compare with the fit's corrected standard error. The last should take its raw report from `_retarget_draw`, so that its checks of incomplete designs survive.

**m2. Say that one label goes up.** A direct retarget of a derivative C-TMLE reads `experimental` today and `supported` after the repair, as the fit does. §1 says that callers get the sparse-arm treatment and nothing else, and §2a leaves derivative fits out of its list of label changes.

**m3. Pin a walk that runs out of steps.** At new bounds a solve can fail where the fit's did not. Each such case I made was `experimental` for its bounds, so I found no wrong label. Add a test that such a retarget never reads `supported`, or hand it to X413's `not_solved` in writing.

**m4. Order.** §4 and §8 tie the build to X413. Move the caution tests (`caution.py`, codes and counts) to X413's own list, and build on main.

## Can it ship before X413?

Yes, and it should. The correction and the count live in `_leveraged`, which main already has. Nothing in the rule reads X413. On main the same call restores the interval and the label together, so there is no reason to ship the interval alone. Afterwards X413 changes what that call stamps, and its cautions reach a retarget through the same single call. X413 needs one line in its plan: check `thin_data` and `few_rows` on a direct retarget. The condition of M1 goes away with the labels.

X385 does not block it either. Its branch changes other lines of `tmle.py`, and the defect is the same there.

## Open questions

Keep the method public: agreed. Promise equality with one split only, and the linearized replicate variance: agreed.
