# X11 PR F1 implementation review: the stacked report of the learned-rule value (part (e))

Reviewed: `git -C /home/user/x11-pr-f1 show b64c149` (code, tests and docs in one commit, on main
`3a17ea5`), against `X11-wave2-plan.md` rev 2.1 section 2 and sections 9 to 11, the plan review
(findings 1 to 3 and 10 on (e)), `X11-source-reads.md` (e), `CLAUDE.md`, and the implementer's
notes `X11-F1-impl-notes.md`. Reviewer: Opus, 2026-11-01.

## Verdict

APPROVE WITH CHANGES. No blocker, no major finding. The findings are wording and coverage:
remedies that land a caller on the experimental report without saying so, one user-guide claim
that drops the weight condition, a missing round trip of the new record fields, and some stale
text.

The construction is right. Under one pooled $\varepsilon$ with unit fluctuation weights, the
weighted pooled score $\sum_i w_iH_i(Y_i-\bar Q^*_i)=0$ makes the pooled plug-in
$W^{-1}\sum_i w_i\bar Q^*(d_i,W_i)$ equal to the one-step at $\bar Q^*$. That plug-in is exactly
$\sum_v (W_v/W)\psi^*_{nv}$ when $\psi^*_{nv}$ is the fold's weighted mean, so the target is
$\sum_v (W_v/W)\Psi_{d_{nv}}(P_0)$. The linearization
$\hat\psi-\tilde\psi^s_{0n}\approx W^{-1}\sum_i w_iD_{v(i)}(O_i)$ follows from JCI Theorem 6 fold
by fold, with the weights carried through. The variance identity in the docs and in W-e1 is the
plan-review identity, with the cross term. The record is built for both reports from the
nuisances and the targeted fit. `fold_weights` returns $W_v/W$ from `fold_masses`, and the truth
helper, the stratum targets and the repeats mean all read the fold weights of their scheme. The
refusal table matches the plan: row 10 is gone, row 8 is kept for both reports, `repeats` with
`id=` is kept, and strata and fold targeting are admitted experimental. Nothing in the diff
claims a registered study.

Checks I ran (`PYTHONPATH=src:. pytest -q -n 8`):

- `test_learned_rule_stacked.py`, `test_learned_rule_refusals.py`, `test_learned_rule_split_mean.py`,
  `test_learned_rule_strata.py` and `test_datasets_treatment_rules.py`: 194 passed. One
  `ConvergenceWarning` came from the new stacked fit in
  `test_an_empty_stratum_in_a_validation_fold_names_the_stacked_report` (finding 6).
- All 22 `tests/unit/test_learned_rule*.py` modules, `test_documentation_api.py` and
  `test_capability_row_predicates.py`: 1,074 passed.
- `test_documentation_prose.py`, `test_documentation_links.py`, `test_learned_rule_persistence.py`,
  `test_learned_rule_bound.py` and `test_support_key.py`: 3,710 passed. The prose ledger needed
  no change. I did not run `nox -s docs`.
- Scratch probes on stacked fits of `law_frame(400, 0)`, without committing them:
  - `dot(fold_weights, fold_estimates) == psi` holds exactly for rows, strata, weights,
    weights with strata, fold targeting with weights, and a `q_bounds` continuous outcome, so
    the unscale path of `stacked_fold_estimates` holds.
  - `save`/`load` and `dumps`/`loads` keep the stacked record, including `scheme` and
    `fold_masses`.
  - `retarget` reproduces the point, the curve and the variance exactly.
  - Under `repeats=3` with weights, the point is the mean of the split estimates, the variance
    is `influence_variance` of the mean curve, and that curve has mean -3e-17.
  - For a stacked fit with strata, every stratum variance equals `influence_variance` of its
    curve, with and without weights and at R = 2. So R = 1 and R > 1 use the same rule for
    every name.
  - `simulated_confounding` (marginal and stratum aliases) and `refute(..., "placebo")` run on
    a stacked stratified study fit. The zero-strength cell reproduces the estimate, and each
    stratum's placebo mean sits at that stratum's outcome mean.

### Construction checks

| item | judgment |
| --- | --- |
| point $\sum_v (W_v/W)\psi^*_{nv}$ | **Correct.** W-e2 rebuilds the fold values from `fluctuations["regime"].targeted` by hand, unweighted and weighted, on an unequal cluster plan (folds 85 to 113 rows). The point matches to 1e-12. The $1/V$ mutation misses by 1.5e-4 and 5.9e-4 against a 1e-4 floor, and the weighted $n_v/n$ mutation misses by 1.0e-3 against 5e-4 |
| curve $\phi_i=w_i(Z_i-\hat\psi)$ | **Correct.** W-e1 rebuilds $Z_i$ longhand from the oracle $g$ and each fold's targeted table on the exact law, and matches the stored curve to 1e-9 |
| variance and identity | **Correct, with the documented factor $n/(n-1)$.** The stored value is the centred rule $\{n(n-1)\}^{-1}\sum(\phi_i-\bar\phi)^2$, and W-e1 checks `variance*n(n-1)` against $\sum(Z-\hat\psi)^2$ to 1e-9. The witness is nonzero: $\min_v\lvert s_v\rvert>10^{-2}$, the cross term is -0.441 and the between term 0.068, so the stacked variance falls below the fold second moment. The two-fit case at equal folds reproduces the fold-evaluated $\sum D_i^2/n^2$ at a shared $\varepsilon$ |
| centring | **Correct.** The curve's mean is below 1e-9 on the exact law and below 1e-8 per split under repeats. The docs say $\bar\phi=0$ to solver tolerance |
| fold targeting | **Correct.** $\lvert s_v\rvert<10^{-9}$, the cross term vanishes, and the point is still `dot(fold_weights, fold_estimates)` |
| fold weights everywhere | record: `fold_masses` on the mean-one scale and `fold_weights=W_v/W` (W-e2). Truth helper: `np.dot(fold_weights, values)` (`treatment_rules.py:292`), tested on an unequal plan against an independent sklearn refit, with the $1/V$ mutation 5.8e-4 off. Strata: $W_{v,s}/W_s$ (W-e4, exact law, weighted and not). Repeats: the mean of the split points, each with its own weights (W-e3) |
| strata | **Correct.** The shipped stratified fluctuation solves each stratum's pooled score under $W_{v,s}/W_s$ (below 1e-9), and each fold's own score stays above 1e-3. That is the plan-review finding 10 check |
| refusals before learners | Row 8 (strata with `id=`, both reports), row 10 (`repeats` with `id=`, now reached by the stacked report too, tested) and the general X61 strata-with-fold-targeting refusal all fire before learners. The bound refusal (`omitted_variable.py:468`) runs before any computation |
| support | The key reads `("stacked",)` and the label is experimental. `unequal_clusters` stays for any learned-rule fit with unequal sizes, and the test checks it. No `_support.py` logic change was needed |

## Findings

1. **MINOR. The shared remedies now send callers to the experimental report and do not say
   so.** `LEARNED_RULE_CONFIGURATION` (`src/cleverly/interventions/learned.py:133`) and
   `_LEARNED_RULE_METHOD_CLAUSE` (`src/cleverly/learners/crossfit.py:112`) give the minimum that
   runs. A caller who follows the row 9 remedy (`cross_fit=True`) or the API redirection in
   `interventions/base.py:568` gets `cv_evaluation=False` by default on both layers, which is
   the unregistered stacked report. A fold-evaluated report covered by four gated studies is
   one keyword away. That is not a misdirection, because both run and the result carries
   `experimental`, but the remedy should name the registered path. Fix: append one clause to
   both strings, for example "; cv_evaluation=True (CrossFitting(fold_evaluation=True)) gives
   the fold-evaluated report that the registered studies cover". Update the quoted remedy in
   `cv-tmle.md` (the `learned_rule=` row and the `CrossFitting(n_folds=1)` row), and update
   `METHOD_REMEDY` / `LEARNED_RULE_CONFIGURATION` in `test_learned_rule_refusals.py`. See Q1.

2. **MINOR. The user guide says the default weights each fold by its share of the rows, with no
   weight condition, and still calls the target "the average".** `docs/user-guide/estimands.md:237`
   says "weights each fold by its share of the rows". Under `weights=` the share is of the
   weight mass, and the fit admits known weights. `estimands.md:183` says the fit "reports the
   average of the values of those rules", which is now true only of the fold-evaluated report
   the example uses. The CLAUDE.md rule is that a condition a claim needs stays. Fix: "by its
   share of the rows (of the total weight, when you pass `weights=`)", and at line 183 "reports
   an average of the values of those rules, weighted by fold" or "the average ... (equal
   weights in the example below)". The table row at line 230 ("the fold estimates") could add
   that under the default they describe each fold and are not separate estimates. The
   paragraph at line 234 says "Either way the fit needs ..." and reads as complete, but
   estimated weights, `n_bootstrap`, and strata with `id=` also refuse. Say "needs, among
   other things," or link the refusal table.

3. **MINOR. No round-trip test of the stacked record.** `LearnedRuleSplit` gains two fields
   (`scheme`, validated in `__post_init__`, and `fold_masses`), and `TARGET_KIND` changes from
   a string to a dict. `test_learned_rule_persistence.py` and the strata round trip
   (`test_learned_rule_strata.py:678`) use fold-evaluated fits only. My probe shows that `save`
   and `dumps` keep the stacked record, but nothing pins it. Fix: parametrize one round trip
   over `cv_evaluation`, or add one to `TestTheRecordAndTheSurfaces` in
   `test_learned_rule_stacked.py` that asserts `restored.extra["learned_rule"] == ...` and
   `restored.extra["learned_rule"].splits[0].fold_weights == ...`. Add a stacked `retarget`
   check too, which my probe shows is exact.

4. **MINOR. Stale text about part (e) outside the diff's docs list.**
   - `docs/technical-reference/method-evidence/learned-rule-cvtmle.md:23` still says polle's
     Algorithm 4 is "a different construction that X11 part (e) holds". It now ships. Reword
     to "a different construction, which ships as the stacked report (experimental; see
     learned rules)". The comparator verdict is unchanged, so this is not a study change. If
     the page is generated from the study record, change the source and note the
     result-neutral edit.
   - `mean_over_splits` docstring (`learned.py:856`) still names only the fold-evaluated
     variance rule. Add "and `influence_variance` for the stacked report", as
     `TMLE._combine_repeats` now says.
   - `point-treatment-tmle.md:1257` and `:1496` link "[the stacked report](#learned-rules)
     below". The heading `#### The stacked report` (line 1527) is unique in the page, so link
     `#the-stacked-report`. The roadmap and `cv-tmle.md` links to `#learned-rules` can stay.

5. **MINOR. Admitted compositions without a stacked witness.** The compositions table at
   `point-treatment-tmle.md` admits "a rule learner" and `id=` under the stacked report. No
   test fits `loss="blip"` or `loss="weighted_classification"` with `cv_evaluation=False`, so
   nothing checks that the stacked record's `score_quantiles` and the rule-learner path build.
   The clustered stacked variance is likewise read only through the row rule of the clustered
   curve (W-e2's weighted case), never against the cluster-total rule. Both reuse shipped code,
   so a smoke test of each is enough. For the rule learner: a stacked blip fit runs, its record
   has `scheme == "stacked"` and non-empty `score_quantiles`, and
   `dot(fold_weights, fold_estimates) == psi`. For clusters: the stored variance equals the
   centred variance of the cluster totals of the curve, computed by hand.

6. **NIT. The stacked remedy test fits a non-converged stratum.**
   `test_learned_rule_strata.py:670` checks only `np.isfinite` on a fit whose 3-row stratum
   leaves the iterative fluctuation at relative score 5e-4 after 20 iterations
   (`ConvergenceWarning` in the run). Because the test is there to show that the remedy works,
   assert the fit status, or give the rare stratum enough rows (for example 15) so that the
   remedy fit converges. Otherwise silence the warning with a comment explaining why.

7. **NIT. The summary line is awkward and names weights on unweighted fits.**
   `LearnedRuleRecord.describe` (`learned.py:811`) renders "the average, weighted by each
   fold's share of the rows (of the weight mass under weights=), 0.183 to 0.218, of the values
   of the 5 rules ...". The range sits mid-phrase, and the weight clause appears without
   weights. Suggest "Target: the average of the values of the 5 rules learned on the training
   folds, weighted by each fold's share of the rows (fold weights 0.183 to 0.218), each
   evaluated ...". Pick "rows" or "weight mass" from the data (pass `is_weighted` to the record
   or keep it on `LearnedRuleSplit`). The data-scientist summary should not carry
   "`weights=`" jargon.

8. **NIT. W-e1's "mutation" is an arithmetic control.** `test_control_dropping_the_cross_term_fails`
   compares the stored variance with `within + between` built from the rebuilt terms. It shows
   that the cross term is material, which is what the plan asked for. The load-bearing library
   check is `stored ≈ total` with $Z$ rebuilt from the oracle. The identity assertion
   `total == within + cross + between` is algebra, and it holds for any numbers. In
   `evidence.md` and the docs, "a mutation that drops it fails" is accurate only in that
   sense. Saying "a variance without the cross term misses the stored value" avoids implying a
   library mutation.

9. **NIT. "Both extra terms are $o_P(1)$ under C3" needs its scale.** In
   `point-treatment-tmle.md` (stacked subsection) and the plan, the terms are sums of $n$
   summands. $n^{-1}$ times each is $o_P(1)$, and the cross term is even $o_P(n^{-1/2})$ after
   that scaling, since $s_v=O_P(n^{-1/2})$. Write "divided by $n$, both extra terms are
   $o_P(1)$ under C3".

10. **NIT. The `learned_rule_truth` refusal of `repeats > 1` also changes fold-evaluated
    callers.** It used to return the first split's target in silence, which was wrong. The
    refusal is right, and it is tested. Its docstring "Raises" entry covers it. Note it in the
    PR description as a behaviour change for both reports. No caller in the repo passes a
    repeated fit (the notebook-review probe uses one split).

Not findings, checked and fine:
- The cluster-fold and empty-stratum-fold remedies (`tmle.py:3966`, `_strata.py:571`) now offer
  the stacked report to a learned-rule fit, and the stacked fit runs in both cases (tested).
  Arm fits get the same text as before, so no other estimand's message changed. The OVB
  refusal's remedy is the fold-evaluated fit, which the test runs.
- The identification texts (`targets/builtin.py`, `study.py`) are scheme-neutral with
  $\omega_v$. That is right, because identification is fixed before the method.
- `_support_rows.py` adds a comment only, and no P11 row keys `stacked`.

## The implementer's open questions

1. **Should `LEARNED_RULE_CONFIGURATION` point to the fold-evaluated report?** Keep the
   scheme-neutral minimum as the requirement, because both reports fit and a refusal remedy
   should state what is needed. Add one clause that names the registered path (finding 1). Do
   not replace the minimum with `CrossFitting(enabled=True, fold_evaluation=True)` as the
   requirement: that would again say the stacked report is required to be off, which is now
   false. The bound refusal already names the fold-evaluated fit, which is correct there.

2. **Generalise the stacked bound now or keep it refused under (n2)?** Keep it refused in F1.
   The functional is well posed, with representer $\sum_v (W_v/W)1\{a=d_v\}/g$. But the
   shipped bound's $\nu^2$ estimate has the Donsker-type issue that (n2) already records, and
   the generalisation needs its own exact-law bias witness. Under `weights=` the $W_v/W$ are
   sample quantities, so the witness must also check that the representer uses the realized
   masses. F1 is already large, and the refusal names the right remedy. Record the
   representer formula in (n2), as the diff does in `validation-methods.md`.

3. **Should the study declaration state the $n/(n-1)$ variance form?** Yes. State the exact
   stored rule for each cell before the run:
   - rows cell: $\{n(n-1)\}^{-1}\sum_i(\phi_i-\bar\phi)^2$, with $\bar\phi=0$ to tolerance;
   - cluster cell: the shipped cluster-total rule, with its small-sample factor, and the
     reference distribution (normal at 200 clusters, since the $t$ rule applies only below
     40).

   At n = 2,000 the factor is 1.0005, which is negligible for coverage. Stating it keeps the SE
   ratio and the `noise_control` (SE × 0.8) arithmetic exact, and it ties the declaration to
   the code. Also declare in the claims that the stacked interval can be anti-conservative at
   finite n through the cross term. The rows cell at equal folds measures the cross and
   between terms (the plan says it "measures the centring"), so report the realized mean of
   both terms over replications as a diagnostic.
