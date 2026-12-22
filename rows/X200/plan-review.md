**Verdict: amend then implement.**

Review 1 of [plan.md](plan.md) rev 1, plans commit `0e98f840`. Code read at cleverly-tmle `4b1b2f40`.

Counts: blocker 0, major 4, minor 1, nit 2.

The code design (A, B, C) is right. I applied it to a scratch worktree and it removed the order
dependence in every configuration tried. The findings are about the tests: one existing test fails
under the plan, and three planned tests can pass with a component removed or without the acceptance
check.

## Verified claims

"Head" is `4b1b2f40` plus A, B and C as the plan describes them. "Law" is `repro.py`'s law and seeded trees.

| claim | check | result |
| --- | --- | --- |
| The cause is the listing order at `exposure_ranking.py:1375-1376` | read; base against head on the law, all six orders | base moves 1.04 in all five other orders; head moves 0 |
| Head is exact for the whole call | `to_frame()` and `correlation` compared with exact equality, no sorting, six orders | equal under max-T, BH, `keep_fits=False`, `id=`, `weights=`, `delta=`, in-sample fits, candidates named in `covariates=`, `adjust_for_other_candidates=False`, and learners holding a `RandomState` instance |
| Fits, seeds, folds, engine copies | read `_checked_candidates` and the fit loop; the runs above | no finding. Each candidate has its own shallow copy of the template, and no state passes between fits |
| Facts, support key, assessment | read; `validate()` on two orders | no finding. `validate()` had the same statuses; its details list the candidates in listing order, as the plan declares. `first_fit` gives the first listed candidate's header facts, also declared |
| Sensitivity and refutation | read only; not run | they take each fit's stored adjustment set and one common seed (`:848-849`) |
| Plan function | read `:1862`; it uses the same generator | no finding. Its rows keep the listing order, as declared |
| Canonical key is total and deterministic | 18 names, 500 shuffles: empty text, `0`/`00`, `01`/`1`, Devanagari one, `X²`, a lone surrogate | no ties, one order. See finding 7 for the one exception |
| Rejected alternatives | read | no finding; both rejections hold |
| `variable_importance` is unaffected | law `:44` is in canonical order; replay of 3 laws x 2 configurations x 2 seeds at n = 4,000, base against head | estimates, p-values, adjusted p-values, adjustment sets and correlation identical by name. C changed the entry order in 9 of 12 runs; the study reads by name (`fit_order`, `fit_correlation`) |
| No other registered study calls `rank_exposures` | `git grep` over `tests/` and `reviews/` | true. The other manifests only name the module. The tutorial sweep is the only other committed record |
| The sweep stands | tutorial law at seeds 0, 1000, 1001, 1002, default ranking, base against head | largest move 8e-16, and `sweep.csv` stores six significant digits. It is not a registered study, so it needs no `recorded-before.md` row |
| Notebook outputs change | seed 0 | true: `teach_back` and `home_health_referral` tie at 0.9122 and swap |
| Docs list | `git grep` over `docs/` and `tests/`; `tests/docs_map.py:741-754` | no finding. The order promise appears only at `rank-exposures.md:117` and `validation-methods.md:5822-5830`, both listed |
| Other `rank_exposures` tests | `test_rank_exposures.py`, `_plan.py`, `_max_t.py`, `_retention.py` on head | all pass except finding 1 |

## Findings

1. **Major. Change B breaks the X160-F1 regression test, which test 7 says passes unchanged.**
   `test_the_candidate_order_moves_no_adjusted_p_value` (`tests/unit/test_rank_exposures_max_t.py:385`)
   has a control that replaces `_canonical_step_down` with a draw in the order it receives, and
   requires `spread > 1e-3` (`:415`). After B the rows arrive already sorted, so the control no
   longer depends on the listing order. On head: `assert 0.0 > 0.001`, 1 failed.
   The acceptance criterion "preserve the X160-F1 draw regression" is not met as planned.
   *Remediation:* keep the end-to-end half of the test. Move the control to `_canonical_step_down`
   itself: permute `labels`, `pvalues` and `correlation` together, require equal results keyed by
   label, and require the draw in the given order to move them by more than 1e-3. Do not drop or
   loosen the control. Correct test 7.

2. **Major. No planned test fails when B is removed.** With A and C only, test 1's comparison
   still passed exactly under max-T, BH, `keep_fits=False`, `id=`, `weights=` and `delta=`,
   correlation included. B is observable where two rows tie on both the adjusted and the own
   p-value. Section 1's reason for B (bit-identical correlation and draws) was not observable here.
   *Remediation:* add a witness with two strong candidates whose p-values are equal. With n = 4,000,
   `Y = 5 X1 + 5 X2 + noise`, both p-values are 1e-15: without B the entries follow the listing
   order, with B they are always `X1`, `X2`. Assert the double tie. State this tie as B's reason.

3. **Major. Test 6 can pass without C.** It asserts that the adjusted p-values tie, but not that the
   own p-values oppose the canonical order. If they agree, B alone gives the expected order.
   *Remediation:* use a tie in which the canonically later row has the smaller own p-value, and assert
   that. The tutorial draw is an example: `teach_back` and `home_health_referral` tie at
   0.9122.

4. **Major. The fixed-order control never permutes the candidates.** scope.md asks for the
   comparison after permutation to include the fixed-order control. Test 3 checks only that
   `covariates=` keeps its order and that reversing it moves the estimates.
   *Remediation:* in test 3, also run every permutation of `candidates=` with the other candidates
   named in a fixed, non-canonical `covariates=` order, and require exactly equal frames. This
   passes on head.

5. **Minor. The seed half of the promise is tested at the default seed only.** scope.md asks for the
   promise to be checked against the seed and the entire fit.
   *Remediation:* run test 1's max-T case at one nonzero `multiplier_seed` as well.

6. **Nit. Two line citations are one off.** `_canonical_key` starts at `:1126`, not `:1125`, and the
   entry sort is at `:1678`, not `:1679`.

7. **Nit. `_canonical_key` raises on a digit run over 4,300 digits** (`int()` limit, `ValueError`).
   Today only max-T reads the key; A and B extend it to BH. No realistic column name reaches this.
   No action needed.

## Remediation (rev 2)

| finding | adopted | where |
| --- | --- | --- |
| 1 | yes | section 4, test 7: the control moves to `_canonical_step_down`, bounds unchanged |
| 2 | yes | section 1 item 2 and section 4, test 6 |
| 3 | yes | section 4, test 5 |
| 4 | yes | section 4, test 1, the fixed-order case |
| 5 | yes | section 4, test 1, the nonzero seed |
| 6 | yes | section 3 |
| 7 | no action | as the review says |

## Review 2

**Verdict: implement.** Rev 2, `0e98f840..af0c80b89`. Counts: blocker 0, major 0, minor 1, nit 0.

Findings 1 to 6 are fixed where the remediation table says, and finding 7 needs no action. The new
section 4 is sound: each of A, B and C has a test that fails without it (run on `304cd32d`, with the
defect in its test file repaired in scratch), and the X160-F1 bounds are unchanged.

1. **Minor. "Seeded learner" is not the whole condition.** Sections 1 and 7 limit the promise to a
   seeded learner. The default `TMLE` cross-fits with `random_state=None`, so its fold split also
   changes on every call. *Fix:* name the estimator's `random_state` beside the learner's seed. The
   docs took the wording over: see finding 3 of [impl-review.md](impl-review.md).
