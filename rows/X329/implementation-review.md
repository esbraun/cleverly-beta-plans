**Verdict: approve after the minor documentation fixes. No finding changes a label or a number.**

Commit read: cleverly-tmle `e280f271`, diff `86918701...e280f271`, against plan rev 3. Counts: 0 blocker, 0 major, 3 minor, 5 nit.

## Verified

- **Plan conformance.** Every code, test, ledger, evidence-page, roadmap and user-guide item of the plan is in the diff, except two docstrings (finding 2). Nothing outside the plan changed.
- **Labels, traced on real fits.** Each value read its own regime column with one block, each contrast and the natural course read by arm:
  - rules named `r][S=1` and `r vs s`, at a level of an intermediate;
  - a learned rule beside a known rule and the natural course, and beside known rules with strata;
  - two repeats with clusters; three arms; the optimal rule; a fit with `cv_evaluation=False`;
  - a deterministic regime beside a stochastic one.
- **Name matching.** Equal rule labels are refused (`DataError`). A rule label that collides with a stratum alias is refused by an older check. Codes equal column indices (`names[r]` is code `float(r)`), and names are the same in every draw.
- **Refused combinations.** A cross-fitted rule refuses a missing outcome and a missing treatment. `CTMLE` refuses `learned_rule=`, and `DRTMLE` refuses an intermediate, so neither reaches the new path by those routes.
- **No estimate reads `supported` that should not**, given the settled scope: the one-block path needs `cross_fit`, a 0/1 column and a value name. A rule with no follower gets count 0 and `nan` still labels.
- **Mutations** (mine, on a scratch worktree). Each failed at least one test: reading any regime's rows; dropping the empty-regime zero; dropping the 0/1 check; breaking the stratum name.
- **Test margins.** By-arm counts are 13.9 (S5, replicate 1) and 1.0 (S4, replicate 1010) against the floor of 20; their one-block counts are 180 or more. The in-sample test reads 57 by arm and 252 as one block against 160. The parity cases need by-arm under 0.9 of one-block and read at most 0.31. No label sits near a floor.
- **Numbers.** Recomputed from the author's stored pilot files in `/tmp` and the committed parquet: 896 fits cover 0.959; the 80 draws cover 0.850 (0.721 to 0.936), SE/SD 1.02, bias 0.85 SD; the lowest tenth (at most 59) covers 0.90, 328 of 408 unlabelled; `Static(0)` 0.81; all draws 0.953; 27, 20 and 476 labelled draws. The in-scope shares and coverages of the page note and ledger row match the author's refit logs, which I did not rerun.
- **Acceptance.** The author's logs read all supported for S4 (4 estimates, 4,000 draws) and, finished during this review, S5 (2 estimates, 4,000 draws). The author's targeted run finished with 5,274 passed.
- **My runs.** `test_documentation_prose`, `test_recorded_before`, `test_support_reason_text`, the X329 tests, ruff on `src` and `tests/unit`, the format check on the whole tree, and mypy on `tmle.py` pass. `test_method_evidence` and `test_inference_status_registry` did not finish in my time limit, so I give no verdict on them. I did not build the docs.
- **`docs_impact` waivers are right.** `index.md` does not mention T47 and `point-treatment-tmle.md` does not describe this count.
- **Text match.** No other reason text in `src` holds "rows that follow the rule". In a summary with both cases, the rule's value got the new sentence and the contrast kept the old one.
- **Siblings.** The longitudinal label reads one count over a history's followers (established by the plan review). I found no other by-arm count applied to a single rule's value. No label or key reads a learner. No compatibility code, and nothing specific to a Python version.

## Findings

### 1. Minor. The new table puts one case in the wrong row
`docs/technical-reference/inference.md:648`. Row 1 covers a known deterministic rule "beside them [a learned or optimal rule] or at an intermediate level". A deterministic regime beside a **stochastic** one also takes the one-block path, because `regime_counts` returns `None` for the whole fit. By the table it falls under "every other composition", the smallest arm count.

Input: `TMLE(interventions=[Static(0), Static(1), Stochastic(coin)])`, cross-fitted, P(A = 1) = 0.02. `Static(0)` counts 785 (one block) and is unlabelled; the table implies 15 and a label.

Fix: "a known deterministic rule beside a learned, optimal or stochastic one, or at an intermediate level". Adding `Static` beside `Stochastic` to a test without an intermediate would cover the route; the present stochastic test uses a level.

### 2. Minor. Two docstrings the plan lists still state only the old rule
`_arm_leverage.py`, `label_sparse_arms`: "where the smallest count among the arms its clever covariate divides by is under the floor". `tmle.py`, `_with_leverage`: no mention of a rule's followers. Plan section 3 lists both. Section 7 leaves `label_sparse_arms` to X319 and `_with_leverage` to X313, so the plan contradicts itself.

Fix: add one clause to each, or record in the plan and with those threads that they carry it.

### 3. Minor. The coverage reading in `inference.md` has no source
`docs/technical-reference/inference.md:654-657` gives 0.959 on 896 fits with no link. The documentation rules ask for evidence with each material claim.

Fix: link the section "Draws whose rule sends few rows to one arm" of `learned-rule-ovb-limits.md`, which holds the reading.

### Nits

4. `tmle.py`, `_composition_labelled`: the `followers` text "with a recorded treatment" cannot be reached. A missing treatment refuses `cross_fit=True`, and `_own_regime` returns `None` without it. Remove it.
5. `_support_rows.py`, T47 limits: "0.85 on the 80 of 4,000 such draws" reads as if all 4,000 were such draws, and "few" is not defined. Write "0.85 on the 80 of 4,000 draws at z = 1 whose smaller arm count was below 20".
6. `RULE_FOLLOWERS` is already the name of a different constant in `_summary/vocabulary.py`. Rename the new one, for example `RULE_FOLLOWER_ROWS`.
7. The full reason of a one-block label still opens with "weights of an arm this estimate reads" before "rows that follow the rule". The plan keeps the shared text on purpose; no action needed here.
8. The new sentence in `docs/user-guide/inference.md` and the new paragraph in `docs/roadmap.md` F44(e) are not rewrapped.

## Remediation

Minor 1 and 3: fixed in `inference.md`. Minor 2: `label_sparse_arms` states both rules; the `_with_leverage` docstring says only that these estimates take the label below the floor, which stays true, and X313 edits it. Nits: the unreachable text is gone, T47's sentence is reworded, the constant is now `COUNTED_RULE_ROWS`, lines are wrapped. The shared reason text stays, as the plan says.
