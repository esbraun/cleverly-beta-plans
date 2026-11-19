# Fix-9 implementation review 4: support-only classifier steps (2a18f1e2)

Commit `2a18f1e2` on `fix9/support-steps`, parent `9debbd19`. The same patch is `cf1fc429` on the
integration line (`git range-diff` shows them equal). I reviewed it in `git archive` copies of both
commits, with the repository `.venv` python and `PYTHONPATH` pointed at each copy. Probes and their
outputs are in `probes/impl-review-4/` (`README.txt` holds every number quoted here).

## Verdict

**Changes requested: two blocking findings.** The code does what its rule says. The new witness is
real and its mutation fails as it should. No validation gate was eased. The blockers are elsewhere.
A sentence on the same docs page now says the opposite of the code (B1). The rule also drops a step
the true ratio has whenever a bounded dose is left undeclared, and the claimed results leave that
cost out (B2). B2 needs a decision. The one-sided rule in B2 keeps both the fix and the step on
every law I probed.

Tests run on the commit copy:

- `test_classifier_policy_steps.py` and `test_mtp_declared_support.py`: 33 passed.
- 16 related classifier-route files: 766 passed. The files are `test_classifier_ratio_controls`,
  `test_mtp_atoms`, `test_mtp_component_atoms`, `test_mtp_pricing_design`,
  `test_mtp_route_operations`, `test_mtp_tail_size`, `test_mtp_tuned_caps`,
  `test_point_tuned_caps`, `test_policy_point_exact`, `test_policy_variance`, `test_ratio_route`,
  `test_longitudinal_mixed_node`, `test_mtp_vector_support`, `test_point_tuned_components`,
  `test_mtp_tuned_components` and `test_density_ratio_vector`.
- `test_documentation_prose.py`: 25 passed.
- The new tests against the parent's `src/`: 4 fail, as they should. They are W11b
  support-term-true, W11b held-out maximum (draw 0: 0.038 against 7.37), W11d continuous, and T-A5
  classifier.

## Blocking

### B1. `estimands.md` still describes the old rule, about 40 lines below the edit

`docs/user-guide/estimands.md:522-524`, under the `Support(lower, upper)` paragraph, reads: "On the
default route the declared range tells the learner where a moved dose leaves the support. Without
it the fit uses the range of the doses it trains on." After this commit the second sentence is
false. Without a declaration, the support term is true on every row. The page now contradicts
itself: the edited paragraph at 477-481 says the learner "gets no edge to work from". Rewrite the
sentence to match whichever rule B2 settles on.

### B2. An undeclared bounded dose loses a step the true ratio has, and the claims omit it

**Theory.** Equation (3) of Díaz et al. (2023) is
`r(a,h) = sum_k 1{b_k(a) in I_k} g(b_k(a)|h) |b_k'(a)| / g(a|h)`. The ratio jumps in `a` in two
ways:

- where a piece-domain indicator `1{b_k(a) in I_k}` jumps, which gives the cap and breakpoint
  columns;
- where `b_k(a)` crosses the true support edge of `g` and `g` is positive at that edge, which gives
  the support term.

The support step therefore belongs at the true edge, declared or not. Declaring is how the user
states the edge, and Equation (3) gives no reason to tie the step to a declaration.

Reading ±∞ is right in two cases: when the support is the whole line (G, C, S), and when the
density falls to zero at the edge. It drops a real jump when the support is bounded, the density is
positive at the edge, and nobody declares it. The commit says an observed range is not a support,
which is correct. It adds that "the true ratio makes no jump at a sample's extreme", which is true
only in the letter. On a bounded support the sample minimum converges to the edge, and the ratio
jumps one shift above that edge. The parent's rule caught that jump by accident.

**Evidence.** All runs use the module's own generic `Logit`, n = 2,000, 5 folds, and 10 to 20 draws
(`t_undeclared.py`, `exp_dose.py`, `rules3.py`, `onesided.py`). The table gives the median ratio
RMSE:

| case, support not declared | shipped (2a18f1e2) | parent | declared | no steps |
| --- | --- | --- | --- | --- |
| law T, `Shift(1, cap=4.5)` | 0.152 | 0.112 | 0.112 | 0.175 |
| `A ~ Exp(1 + 0.5 W)`, `Shift(0.5)` uncapped | 3.68 | 0.072 | 0.041 (`Support(0, inf)`) | 3.68 |

On T, the bottom stretch `a < LOW + 1` has truth 0. Its median bias is +0.238 under the shipped
rule and 0.000 under the parent. On the exponential dose, the mean predicted ratio on `a < 0.5`
(truth 0) is 0.517 shipped and 0.001 under the parent. The shipped design there equals the design
with no steps, bit for bit. The second row is the most common MTP: a non-negative exposure raised
by a fixed amount, often with an atom at 0. That case is now as bad as having no steps at all.

The claimed result list ("T, Bp2, Gscale identical; G, C, S equal to no steps; Gcap kept; G better,
C worse") never covers this class. The study's only bounded laws (T, B, U) are all declared on the
classifier route (`mtp_density_tails_fits.support`), so no pilot cell could show it. The pilot
reread also has S slightly worse (classifier_S pilot: worse by more than 10% on 5 of 20 draws, better
on 0), which the list leaves out.

**Fix options.** The plan owner decides; the probes support (a).

- (a) **A one-sided observed bound.** Per fold, use each side of the training range only when some
  training row's image `b_k(a)` falls beyond that side, so the stack can learn the step there. A
  side no training row can activate gets ±∞, and that side is the one that zeroed G's held-out
  maximum. In `onesided.py` this rule:
  - matches the shipped rule on the W11b witness (r_n/r0 of 1.04 to 1.34 on draws 0 to 4; the
    parent gives 0.000 to 0.009 on four of them);
  - matches the shipped rule on G, Gneg and S;
  - matches the parent on T undeclared (0.096) and on the exponential dose (0.067).

  It is a heuristic and rests on no theorem. The columns are features, though, so the estimand does
  not change. Read the range from the at-risk training rows at a longitudinal node, and from the
  rows off any declared atom. The deleted rows-at-risk witness and its filler control then come
  back.
- (b) **Keep the commit's rule and disclose the cost.** Name the cost in the commit's claims and in
  the plan's result list. Add a unit witness that pins it: an undeclared non-negative dose with a
  shift up, and the gain from declaring `Support(0, inf)`. In the docs, say in plain words what goes
  wrong (see D1), and fill the technical-reference gap (N4).

## Non-blocking

**N1. Stale text tied to the old rule.**

- `src/cleverly/learners/density_ratio.py:59-60`: the `PolicySteps` comment still says "with
  bounds read from ``train``".
- The `train` argument of the closure `_policy_steps` returns (`steps(dose, rows, fold, train)`)
  is now unused. The project keeps no backward compatibility, so drop it from `PolicySteps`,
  `_steps_at` and `_Fitted.train`, unless option (a) needs it.
- `tests/unit/test_classifier_policy_steps.py`, `_mutated_steps` (W11a): it still reads
  `natural[train].min()/max()` when `bounds is None`. Each W11a mutation of Gcap therefore also
  brings back the old rule. The effect is nil. The mutated/shipped ratios are the same with the
  stale helper and with the helper set to ±∞: image Gcap 3.378 and 3.378, identity Gcap 1.818 and
  1.819, and rev3 Gcap 3.345 and 3.345. Still, set it to ±∞ so each mutation removes only one kind of column.

**N2. W11a's Gneg check is now true by construction.** `abs(steps / plain - 1) <= 0.10` compares
two identical designs: the uncapped shift's column is constant and gets dropped. Replace it with an
exact-equality assertion that names the reason, or drop it as evidence. `progress.md` already plans
to drop the G, C and S "steps neutral" readings. No threshold was loosened.

**N3. Studies to regenerate.** The change moves every classifier-route result on a dose of one
column with no declared support. Check that the regeneration list covers each study whose fits take
that path with a learner that does not opt out. `longitudinal_mtp_common`, `mtp_boundaries_common`,
`mtp_pricing_common`, `policy_point_mtp_properties` and `refuter_calibration_band` define learners
with `policy_steps = "omit"`. Fits that use those learners do not move, while other fits in the same
studies can.

**N4. The technical reference never states the step columns.** "Modified treatment policies" in
`docs/technical-reference/point-treatment-tmle.md`, and the classifier row of its vector table, say
"the design holds the covariates ... and the raw doses". They give neither `s_k` and `t_j` nor the
support rule, which is the fact a statistician needs here. The gap predates this commit. This change
alters the rule, so fix it in the row's docs pass.

## Questions asked

**(1) Theory.** See B2. On the other cases:

- **Breakpoints from the data.** Tuned caps (`DoseQuantile`, `SupportBoundary`, `by_fold`) and
  data-derived knees live in `piece.inside` and are untouched. `test_w11b_each_fold_lowers_its_own_tuned_cap`
  passes, and Gcap keeps its gain (0.147 shipped against 0.660 without steps).
- **Discrete atoms.** They keep their own indicators, a collapse interval adds no column, and the
  rule that drops a column equal to an atom indicator is unchanged. The atom case becomes part of
  B2 only when the atom sits at the continuous part's lower edge, as with zero. There the parent
  read the minimum, 0, which happened to be the right edge.
- **Longitudinal path.** `_node_steps` passes the node's declared support or `None`, the same rule
  as the point path, so B2 applies at a node too. The pilot's longitudinal classifier arms move by
  less than their noise (`reread_summary.txt`: `classifier` against `classifier_current`). That law
  uses a capped shift, so it does not exercise B2.

**(2) Code.** This is correct for its rule:

- `declared` starts at ±∞, and a declared NaN bound still maps to ±∞.
- The per-fold map key is unchanged, and `_retained_steps` drops a column per fold. An uncapped
  shift therefore gives exactly the design without steps: `rules3.py` and `exp_dose.py` show
  shipped equal to no steps to every digit, and so does `steps_identity.txt`.
- Vector and joint routes take no steps. `classifier_ratio` refuses steps when the dose has more
  than one column, and `_evaluate_vector` and the mixed-node path pass none.

Callers that relied on the observed-range bounds: `_node_steps` (docstring updated) and
`PolicySet.evaluate_by_classifier` (now reads ±∞). The leftovers are the W11a helper (N1), the
`PolicySteps` comment (N1) and the sentence in B1. `mtp_density_tails_fits` declares T's support on
the classifier route "so its steps read the support's top", which is consistent with the new rule.

**(3) Witnesses.**

- **W11b is a real nonzero case.** The held-out maximum's true ratio is 5.2 to 12.2 on draws 0 to
  9. The shipped estimate stays within 1.01 to 1.34 times the truth on all ten draws. The
  observed-range mutation zeroes 4 of the 5 tested draws (r_n of 0.005 to 0.093) against a threshold
  of 2.
- **The witness's construction holds.** Moving the top dose 1.5 past the next one makes the fold's
  training maximum at most `a - 1.5`, whatever the fold assignment.
- **T-A5 classifier is a real check.** It fails on the parent and passes now. On that law
  (`A ~ U(0, 1 + W)`, shift 0.5) the observed minimum binds, so the bit-identity is not vacuous.
- **The removed witnesses go only with the rule they tested.** They are the fold-read empirical
  bound with its whole-sample control, and the rows-at-risk bound with its filler-dose control. All
  of them tested reading `train` for bounds, which no longer happens. They were not hiding a
  failure. They return if option (a) is adopted.
- **W11d.** The continuous expectation now uses ±∞, and its cap column keeps it nontrivial. The
  node-2 mutation still fails it.

**(4) Gaming.** None found. The W11a thresholds (0.75, 0.10, 0.05, 1.3, 0.15) are unchanged.
T-A5 gained a parametrization, which makes it stricter. No study artifact, gate, provenance file or
prose ledger row was touched. C's loss is reported openly: classifier_C's pilot mean ratio error is
6.89 against 0.48, and C is cluster-warned.

**(5) Docs** (`estimands.md` 477-481; B1 covers 522-524).

- **D1.** "The learner gets no edge to work from" is vague, and it hides the consequence a data
  scientist needs. CLAUDE.md says a condition a claim needs stays, in plain words. Say what happens
  instead. For example: "Without a declared range the learner has to find where the doses stop on
  its own. Near a hard limit, such as a dose that cannot fall below zero under a policy that raises
  it, the ratio is then less accurate. The smallest and largest doses in a sample are not such
  limits, so the fit does not use them."
- **D2.** "A cap or a piecewise policy is then learned where it holds the dose" now follows the
  declared-range clause. It reads as if caps needed a declaration, and they do not. Put the cap
  sentence right after "whether the policy moved its dose", then add the range clause.
- **D3 (nit, wording carried over from before).** "whether the moved dose stays inside it": the
  column records whether the dose the policy would move *from* lies inside the range. "whether the
  dose could have come from inside the range" is closer.
- The paragraph lengths, the absence of em dashes and the prose ledger are all fine
  (`test_documentation_prose.py` passes).
