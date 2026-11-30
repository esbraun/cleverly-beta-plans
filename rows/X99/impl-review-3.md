# X99 implementation review 3: PR 3 (survival, competing-risk and repeated outcomes, `eliminate=`, horizons)

**Verdict: changes required, then merge.** The estimand, the horizon blocks, the at-risk handling
at a declared node $t = 2$, the competing factor and `eliminate=` are all correct, and every
claim the body makes reproduces. Stage B has one correctness bug: when no unit's event falls at
$t - 1$ but some unit's event falls earlier, the scaling range and the constant-component rule
leave out the zero target. Behind that bug is a test gap: no law runs stage B on a survival
outcome at $t \ge 3$, so two of the new at-risk lines are invisible to the suite. Both are small
to fix.

Counts: blocker 0, major 2, minor 5, nit 4.

Scope: `git diff df989d8a..699cbf61` (7 commits, 16 files), against plan rev 6.3 (sections 2.1,
2.2 "Horizons", 2.5-2.6, section 4's rows for B1, B2, B11/M17/M20, B15/M12, section 8 item 3),
`progress.md` "2026-11-30 PR 3" and `pr-body-3.md`.

## What I ran

Every run used `PYTHONPATH=/home/user/cleverly-tmle/src` (or a scratch copy of the package, put
first on `PYTHONPATH` under a directory not named `src`, so that the conftest guard allows it),
`.venv/bin/python` and at most `-n 2`. The `cleverly-tmle` working tree was not edited:
`git status` is clean at 699cbf61. The scripts are in the scratchpad (`exp/edge.py`,
`exp/nonzero.py`, `exp/rq.py`, `exp/mutate.sh`).

- `test_blip_projection_curve.py`, `test_blip_projection_refusals.py`, `test_blip_subpanel.py`:
  **84 passed** (29 s).
- `test_blip_projection_exact.py`, `_prefix.py`, `_stack.py`, `_record.py`,
  `tests/e2e/test_blip_projection.py`: **89 passed** (53 s).
- `test_capability_row_sweep.py`, `test_sweep_coverage.py`, `test_assessment_contract.py`,
  `test_documentation_examples.py`, `test_docs_map.py` with `-k "blip or docs_map or area"`:
  **45 passed**.
- Probes outside the suite, on exact laws:

| probe | result |
| --- | --- |
| Ec at a nonzero stage-A fluctuation (`_Scaled`, $\varepsilon = 0.90$) | B1 gap 1.5e-13, $\max \lvert P_n \mathrm{IC} \rvert$ 1.5e-13 |
| Ec under branch (ii) (main-terms stage B, $\varepsilon = 0.073$) | gap 3.7e-13, mean IC 3.7e-13 |
| R at a nonzero stage-A fluctuation ($\varepsilon = 0.52$) | gap 1.6e-13, mean IC 1.6e-13 |
| El, stage A at $\varepsilon = 0.47$; stage B branch (ii) at $\varepsilon = 0.18$ | gaps 9.2e-13 and 5.2e-12; mean IC the same |
| R with Q's informative $C_1$ (repeated outcome with stage B at node 2): B1, B2, branch (ii) | 6e-16, 1.1e-13, 6e-16 |
| El, declared node 3, events at nodes 1 and 2, nonzero node-3 blip (`edge.py with2`) | B1 8e-17, B2 4e-14 |
| the same with **no event at node 2** (`edge.py none2`), default binomial GLM stage B | **`DataError: GLM: a binomial target must lie in [0, 1]`** |
| the same, saturated Gaussian stage B, uniform $w$ (`none2 gauss unit`) | **B1 misses by 0.0485** (truth (0.155, -0.113), fit (0.107, -0.064)); B2 misses by 4.84 |

- Mutations. Each was a scratch copy of the package with one anchored edit, run against
  `test_blip_projection_curve.py -k "El or Ec"`:

| mutation (`_prefix.py`) | suite | node-3 law (`edge.py with2`) |
| --- | --- | --- |
| a: `full()` leaves the rows that died at $t-1$ at the filler | **13 fail** (B1 at five folds, B2 on El and Ec, M17/M20, ...) | not run |
| b: `result[_dead_at(data, node - 1)] = 0.0` removed | **all 29 pass** | **B2 misses by 3.74** |
| c: the fold regressions' `current = np.where(_dead_at(...), ...)` removed | **all 29 pass** | **B2 misses by 0.015** |
| d: the zero row left out of `pool` | **6 fail** (B1 on Ec, B2 on El and Ec, M17/M20) | not run |
| f: competing factor fitted on all rows at risk, not on `retained` | **4 fail** (B2 El, branch (ii) El, M20, the product test) | not run |

## Item 1: correctness

**The estimand and the horizons are right.** The plan's estimand is in section 2.1 ($w_t$
carries $1\{\text{no event through } t-1\}$) and section 2.2 ("Horizons"). I traced the code
against both.

- `_node_design` builds $\varphi \otimes 1\{h\}$. Each cell at sub-panel horizon $h - t + 1$
  reads only its own horizon's reference and level blocks.
- `_slot_values` picks each slot's columns by the cell's label and its sub-panel horizon. The
  slot reads them from the `msm_fit` of its own cause.
- `_read_node` then projects each slot separately, and the slots share $M$.
- The reported coefficient is therefore $\mathrm{Proj}_w\gamma_{t,h}$ per slot. The stage-A
  design only decides which scores the fluctuation solves. That is why decision 7 needs a
  horizon-dependent error to see a pooled design.
- The default horizons are $t..K$ for each node (`_slots`). An explicit horizon before any
  declared node refuses with the plan's text.

**The at-risk handling at $t = 2$ is right.** I traced it against the plan's pre-node g-formula
with $F$ carrying the at-risk indicator.

- `_observed_after(s)` is $\bar C_s = 1$ and event-free through $s - 1$, so it keeps the rows
  whose event fell at $s$.
- At $s$, `carried` is zeroed on `_dead_at(s)`, so those rows enter node $s$'s regression and
  fluctuation with $R_{s+1} = 0$.
- The fluctuated value is written only on `_at_risk(s)`. The curve's residual at $s$ uses the
  zeroed upper value on the dead rows.
- This is $R_s = E[R_{s+1} \mid H_s, A_s, C_s = 1]$ with $R_{s+1} = 0$ after an event at $s$,
  which is the plan's identification.
- Within a node the order is censoring, then the eliminated cause, then the event. That matches
  `LongitudinalData.eliminating`, and an eliminated event is composite censoring, not a death.
- The law module's `prefix_stage` and `blip_targets` do the same independently. B1 and B2 on El
  and Ec pass to 1e-9 and 1e-10, and mutations a and d fail them.

**The competing factor matches the shipped LTMLE line for line.**
`fit_prefix_retention` fits it as `fit_mechanism` does (`sequential.py:1658-1695`):

- the rows are `at_risk & retained[:, s-1]`;
- the target is the composite `uncensored`;
- the censoring factor is fitted on `censoring_target` (`retained`), so no eliminated event is
  counted twice.

The product reaches `through()`, so it reaches $\kappa$, stage B's loss weight and the curve.
Mutation f (the factor fitted on rows censored by $C_1$ too) fails 4 tests. The fallback
(competing, then censoring, then treatment) gives the same resolved learner as `LTMLE`'s
(`estimator.py:7483`).

**`eliminate=`** is applied to the prepared panel before `_declare` (`blip.py:1056`), so the
sub-panels, the retention and `_censored_before` all read the composite censoring. Without
competing causes it raises the shipped `DataError` before any learner. Nothing is approximated.
The one unsupported composition, a gridded time-to-event panel, is a held design and is already
refused (see m3).

## Findings

### Major

**M1. Stage B leaves the zero target out of its range when no event falls at $t-1$.**
`src/cleverly/longitudinal/_prefix.py:529-536`, `:556`, `:423-427`.

- `dead = _dead_at(data, time - 1)` holds only the rows whose event fell at $t - 1$.
- The padded range and the `constant` test in `target_prefix` add a zero row only when `dead`
  is non-empty. So do each fold's range and `fixed` test in `_fold_regressions`, through
  `rows | dead`.
- The loops, though, zero the rows that died at *every* $s < t$ (`:436`, `:588`, `:625`).
- At $t \ge 3$ with an event at some $s < t-1$ and none at $t - 1$, two things go wrong:
  1. A strictly positive component (any $M$ entry with $w \ge 1$, such as $w\cdot 1\cdot 1$)
     gets a scaled target of $-l/(u-l) < 0$. A binomial stage-B learner then raises: the
     shipped default pseudo learner is the binomial outcome GLM, and `edge.py none2` raises
     `DataError`. A Gaussian learner fits the out-of-range targets without a warning.
  2. A component constant over the rows at risk at $t$ is flagged `constant` and set to its
     level on every row at risk at $s$. The rows that die at $s$ are not discounted, so the
     constant-component path is wrong at oracle nuisances. Under a uniform weight,
     $M[\text{intercept},\text{intercept}] = 1$ is constant, and the fit returns $M_n = 1$ in
     place of $P^\ast(\text{at risk at } t)$: B1 misses by **0.0485** and B2 by 4.84
     (`edge.py none2 gauss unit`; the same law with events at node 2 is exact).

  The configuration is supported and plausible: sparse events, a node with no events in a
  fold, small $n$. The law module gets it right because its range is taken over every row
  observed through $t-1$, deaths at any node included.

  *Fix:* take
  `dead = observed_through(t-1) & ~event_free_through(t-1)`, the union of `_dead_at(s)` over
  $s < t$. Use it for the zero row in `pool` and in the `rows | dead` handed to
  `_fold_regressions`. `full()` may keep zeroing every such row. Add the test of M2 with an
  "events at $t-2$, none at $t-1$" variant, uniform weight and the default binomial stage B.
  It must fail on 699cbf61.

**M2. No law runs stage B on a survival outcome at $t \ge 3$, so two at-risk lines are
untested.** `tests/unit/test_blip_projection_curve.py`, `tests/discrete_law_blip.py`.

- Stage B on a survival outcome runs only on El and Ec, both at $t = 2$. There `_dead_at(0)` is
  empty, and the fold target already holds the zero at node 1.
- Mutations b (the targeted value not zeroed on the rows that died at $s$) and c (the fold
  regressions' target not zeroed) each pass all 29 curve tests.
- On a node-3 version of El (`edge.py with2`), b fails B2 by 3.74 and c by 0.015.

*Fix:* add a law "El3": El with declared node 3, events at nodes 1 and 2, and an $A_3$ term in
$Y_3$, so that the node-3 blip is nonzero. El's $Y_3$ ignores $A_3$, so its node-3 truth is
zero. Then:

- run B1 and B2 on it, in sample and at five folds;
- run branch (ii) with the mean-zero witness;
- add the M1 variant (no events at node 2);
- add a mutation test for b or c.

`edge.py` in the scratchpad is a ready template.

### Minor

**m1. No curve mean-zero witness at a nonzero fluctuation on the competing-risk or repeated
outcome.** `test_blip_projection_curve.py:136`, `:214`. B11 (ii)'s analogue exists for V
(stage A) and El (stage B), but not for Ec or R. The probes above show both hold:

- Ec stage A, $\varepsilon = 0.90$: mean IC 1.5e-13.
- Ec stage B, $\varepsilon = 0.073$: mean IC 3.7e-13.
- R stage A, $\varepsilon = 0.52$: mean IC 1.6e-13.

The two-cause curve is the composition most likely to drop a block, so the witness should be in
the suite. *Fix:* parametrize `test_b1_on_v_a_wrong_initial_is_targeted_per_horizon` over V, R
and Ec (R needs `_Scaled` with the cell-means mechanisms, as `exp/nonzero.py` does), and run
`test_el_stage_b_at_a_nonzero_fluctuation_is_exact` on El and Ec.

**m2. A repeated outcome with censoring before the node is never fitted.** R censors only at
nodes 2 and 3. The probe "R with Q's $C_1$" passes B1, B2 and branch (ii), because the repeated
$Y_1$ enters $H_2$ through `full_history_design`. *Fix:* add that law, say "Rq", to B1 and B2.
It costs one more parametrize entry.

**m3. The grid branch of `horizons=` cannot be reached, and the docs describe it.**

- The grid code is at `blip.py:1220-1229` and `:1300-1306`. The text is in the `BlipProjection`
  docstring, `blip-projections.md:177` ("or grid times on a panel with a time grid") and the PR
  body.
- Only `from_time_to_event` sets `time_grid` (`data.py:1775`; `from_frame` never passes one).
  Those containers are held designs, and `_declare` refuses them before `_horizons` runs.
- So the grid branch is dead code, no test runs it, and the doc sentence promises an input that
  can never arrive.

*Fix:* delete the grid branch and the inner grid mapping, and say "nodes counted from one". If
the code is kept, the docs should instead say that a time-to-event (held) panel is refused.

**m4. The identification conditions do not name the eliminated cause.**
`blip-projections.md:90-93` and the `eliminate=` bullet at `:197-204`.

- Under `eliminate=`, identification also needs sequential exchangeability of $D_s$ given the
  past, and positivity $P(D_s = 0 \mid H_s, A_s, C_s = 1) > 0$, both before and after $t$.
  That is Young et al.'s (2020) condition for the eliminated-cause estimand.
- The page states exchangeability and positivity for $C_s$ only. The bullet points to
  `LTMLE.fit`'s section instead of stating the conditions.
- Row (aw)'s conditions column says "under prevented censoring and eliminated causes" without
  the assumption.

*Fix:* add one clause to the Identification paragraph ("on an `eliminate=` fit, the same for
the eliminated cause $D_s$, with $C_s$ read as the composite") and the same words in row (aw).

**m5. Nothing tests the competing learner's fallback order.** Every curve test passes the same
learner object as `treatment_learner` and `censoring_learner`. A mutation of `blip.py:1097` to
`fallback=self.treatment_learner` would pass. Decision 6 states the order, and the docs repeat
it. *Fix:* fit El with distinct censoring and treatment learners (two `SuperLearner`s with
different candidate names) and no `competing_learner`. Assert that the `competing_learners`
diagnostics name the censoring learner's candidates.

### Nits

- **n1.** `blip-projections.md:191`: "$T \ge t$ means no event of any cause before $t$". On an
  `eliminate=` fit, say "of any remaining cause". The eliminated ones are prevented under
  $E^\ast$, so the sentence is true but reads as if an eliminated event removed the unit from
  the risk set.
- **n2.** `longitudinal-estimators.md`: "on a survival outcome the summary covers the units
  still event-free at the node". Add "or competing-risk", as the summary note `blip_at_risk`
  does.
- **n3.** `eliminate=` without competing causes raises `DataError`, not `CapabilityError`. This
  is consistent with `LTMLE.fit` and fine, but the PR body lists it among the refusals, and
  `scope-and-refusals.md` (rightly) does not. Word the body as "raises the shipped
  `DataError`".
- **n4.** The PR body says "12 decisions"; `progress.md` lists 13.

## Item 2: the decisions

| # | decision | verdict |
| --- | --- | --- |
| 1 | laws V and R specified by the implementer; R on `_CellMeans` | **Accept.** Both are adequate witnesses where PR 3's mutations act:<br>- V has over 5% mass with an event at node 1 (M12), horizon blocks that differ by at least 0.02, and nonzero feature coefficients at both horizons.<br>- R's node-2 feature reads $Y_1$, with coefficients -0.146 (h2) and -0.032 (h3).<br>- Using `_CellMeans` for R is the Mk4 precedent.<br>Neither law runs stage B, which is M2 and m2. |
| 2 | law Ec added | **Accept.** It is the only exact witness of the two-cause slots, and it caught mutation d. It should also carry the nonzero-fluctuation witness (m1). |
| 3 | default horizons: every horizon from each node on; the refusals | **Accept.** This matches `LTMLE`'s default and the plan's "$h \ge t$". The refusal texts match section 1.2. |
| 4 | naming through `_index` | **Accept.** The names are the shipped infixes, so a name maps by prefix to `LTMLE`'s. |
| 5 | stage B at risk: $F$ carries the indicator; dead rows observed after $s$ with target zero | **Accept as theory.** It is the plan's estimand (2.1, open question 7) written as the censoring-only g-formula, and the law module checks it independently. **Reject the implementation as complete:** M1 and M2. The control that drops those rows is good (B1 on El misses by 0.0023). |
| 6 | competing factor in the retention; fallback competing, then censoring, then treatment | **Accept.** It is identical to `fit_mechanism`. Mutation f is caught. The fallback is untested (m5). |
| 7 | pooled-design control under a horizon-dependent error | **Accept.** The reasoning is right: BlipProjection projects each slot itself, so the stage-A design only chooses which scores are solved. A constant logit shift sits in the shared span, and only an error that differs by horizon exposes pooling. The fit is exact at $\varepsilon > 10^{-3}$, with mean IC below 1e-10. |
| 8 | M12 as three edits (rows, `_rows_at`, `nan_to_num` features) | **Accept.** It is the minimal "kept with $H_t$ filled". The container refuses filled post-event values, so the features must be filled in memory. |
| 9 | M17/M20: B1 equals `el_gaps` to 1e-8; B2 asserted as "moves the curve" above the floor | **Accept.** B1 pins the law's exact gap (+0.0064 and +0.0156 on $A_1$), which is the stronger check. The package mutation also changes $\kappa$ in stage A, and the law's 0.20 and 0.33 omit that, so equality would need a second law-side computation of no diagnostic value. The oracle half also asserts that B1 stays exact, so the curve gap is not the side effect of a broken fit. Optional: assert the curve gap is at least the law's pre-node gap times 0.5, to rule out a near-floor accident. |
| 10 | `tol=1e-11` for El at a nonzero stage-B fluctuation | **Accept.** It is still tighter than the estimator default (1e-10), and every assertion stays at EXACT. |
| 11 | refusal-test seed 1 (seed 0 hits a singular GLM in the shipped LTMLE) | **Accept.** Record it in the progress log as a shipped-LTMLE observation, not a blip defect. |
| 12 | layout; no e2e survival test | **Accept.** The refusal module's default-horizons test fits a simulated survival panel end to end, and the module runs in about 20 s at `-n 2`. |
| 13 | no support row change; key records the kind and `eliminated` | **Accept.** It is pinned by `test_the_key_records_...`, and every coefficient stays `experimental`. |

The plan amendments the implementer lists are all needed. Add one more: section 2.5 stage B
should say that the scaling range includes zero whenever any unit observed before $t$ had an
event before $t$ (M1).

## Item 3: tests and mutations

The tests fail for the right reason where they reach:

- M12, the pooled design, the dead-rows control, M17 and M20 each move B1 or B2 by more than the
  floor, through the component they target.
- Each mutation is applied in memory through `_source_mutation.mutate` with `monkeypatch`, and
  is restored at teardown.
- Each M17/M20 law gap is asserted against the floor before the mutation runs.

The curve mean-zero witness at a nonzero fluctuation exists for:

- **survival:** stage A on V (`:136`) and stage B on El (`:214`), each with $\varepsilon > 10^{-3}$
  and the stage-B scores under `tol`;
- **competing-risk and repeated outcomes:** no. They hold in the probes (m1).

The gap is a missing node-3 survival law (M2): mutations b and c survive the suite.

## Item 4: docs

- **No coverage is claimed.** "No validation study has measured their coverage yet" stays. The
  status reads `experimental`, and the validation table lists only exact-law tests.
- **Refusal table.** It is accurate for the three horizon refusals and drops the old
  `implementation_gap` row. Row (aw) is updated accurately: the verdict is unchanged, and the
  steps add the horizon and cause indicators, the at-risk weight and the prevented eliminated
  causes.
- **What to fix.** The page states the at-risk projection, the horizon blocks and the competing
  factor correctly. Fix m3 (the grid clause) and m4 (the eliminated-cause conditions), and n1
  and n2.
- **Summary.** The vocabulary and the `blip_at_risk` note read correctly.

## Remediation

Commits 88e1a36e and f103e0ec on `claude/project-thread-dg0dco`, on top of 699cbf61.

| finding | action |
| --- | --- |
| M1 | Fixed. `_prefix._dead_before(data, t)` is the union of `_dead_at(s)` over $s < t$. `target_prefix` uses it for the pool's zero row, for `full()`, and for the `rows \| dead` passed to `_fold_regressions`, so the padded range, the constant rule and each fold's range all read the zero. New test `test_with_no_event_at_the_node_before_the_zero_target_stays_in_the_range`, run on El3-none2 at a uniform weight with the default binomial stage B and with a saturated Gaussian stage B. Both fail on 699cbf61: 5 failures in all, counting B1 and B2 on El3-none2. All pass now. |
| M2 | Added `laws.law_el3(events_at_two=True/False)`: El declared at node 3, with $Y_3 = \mathrm{expit}(-1.6 + 0.5 L_3 + 0.4 W + A_3(0.8 - 0.6 L_3))$, the reviewer's template. Tests on it: B1 in sample and at five folds; B2; branch (ii) with the mean-zero witness on El3; a witness test that the node-3 blip is nonzero and over 5% of the mass dies at node 1. Mutations b (`result[_dead_at(data, node - 1)] = 0.0` removed) and c (the fold regressions' dead-row line removed) each break the curve on El3. |
| m1 | `test_b1_a_wrong_initial_is_targeted_per_slot` is parametrized over V, R (cell-means mechanisms, `_Scaled` outcome) and Ec. It now reads $P_n \mathrm{IC}$ through `_mean_curve`, like the stage-B witness; the column sum on R was 1.3e-10 over its rows. `test_stage_b_at_a_nonzero_fluctuation_is_exact` is parametrized over El, Ec and El3. |
| m2 | `law_r(pre_censoring=True)` (Rq) uses Q's node-1 censoring. It joins B1 (copies 1 and 5) and B2. |
| m3 | Removed the grid branch in `_horizons` and the grid mapping in `_fit_node`. The docstring, the page and the PR body say "nodes counted from one". |
| m4 | The Identification paragraph adds the exchangeability and positivity of each eliminated cause before and after $t$, with $C_s$ read as the composite (Young et al. 2020). The `eliminate=` bullet points to that paragraph, and row (aw)'s conditions column states it. |
| m5 | `test_the_competing_factor_falls_back_to_the_censoring_learner`: two Super Learners with distinct candidate names and no `competing_learner`. Every `competing_learners` diagnostic names the censoring learner's candidates. |
| n1 | "no event of any remaining cause before $t$; under `eliminate=` the eliminated causes are prevented under $E^\ast$". |
| n2 | The user guide says "on a survival or competing-risk outcome". |
| n3 | The PR body now says the shipped `DataError`, as `LTMLE.fit` raises it, and no longer lists it as a refusal. |
| n4 | The PR body states no count. "12 decisions" was in the handback report; `progress.md` lists 13. |
| decision 9, optional | Declined. The package curve and the law's `prefix_curve_gap` are on different scales: the package's is per trajectory, divided by the normalised weight. A ratio bound would need a second law-side computation. B1's exact gap equality already pins the mutation. |
| amendment 2.5 | Adopted in the plan amendments list (progress.md). The technical reference now states the range rule. |

Checks after remediation: the curve module passes (48), as do all blip modules, the blip e2e, documentation links/prose/api, refusal codes and docs map (6,589 passed). Assessment coverage, assessment contract and summary contract pass (3,647), and so does the capability row sweep with `-k blip` (30). ruff and mypy are clean, docs_impact passes, and the Sphinx -W build exits 0.
