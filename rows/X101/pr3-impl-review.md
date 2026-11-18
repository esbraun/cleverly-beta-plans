# X101 PR 3 implementation review 1

**Verdict: fix then merge.** Counts: 0 high, 1 medium, 5 low, 4 nit. All 7 reported deviations
are accepted, with notes on 2, 4 and 5.

The replay matches design rev 2. The tied-set posterior, the conditioned tie uniform, censoring
conditioned at $A$ and inverted at $A'$, event-first ties, additive levels with the `nextafter`
guard, the numerical check and the preflight are all coded as specified. The fold-plan freeze
changes nothing when no plan is passed: fits and truncation curves are identical to main. One
component has no witness: the conditioning of the cause-tie uniform $R_X$ (M1). The exact law
check is blind to it by symmetry, and the rounded fit never draws a tied set. Add one pointwise
identity check and merge.

Reviewer: adversarial implementation review, 2026-11-18. Scope:

- `git diff 14ce6ded..2f328752` on branch `x101-pr3`, worktree `/home/user/x101-pr3`;
- `f0b215de` (the fold-plan freeze) against its parent;
- `dc369850` (PR 2) is out of scope.

The reference is `rows/X101/pr3-design.md` rev 2. Everything ran serially with
`OMP_NUM_THREADS=1`. The worktree was not edited. Scripts are in
`/tmp/claude-0/-home-user/246f8841-7383-5160-b5d4-ee4f1dd47e9e/scratchpad/pr3impl/scripts/`.

## What I ran

| run | result |
| --- | --- |
| `pytest tests/unit/test_simulated_confounding_continuous.py` | 60 passed, 9.5 s. The slowest test is T14f's n = 2,000 law (4 s) |
| `pytest` on `test_continuous_survival_assessment.py`, `test_continuous_survival_refute.py`, `test_simulated_confounding_survival.py`, `test_plotting_confounding.py`, `test_capability_row_sweep.py` | 1,495 passed (15 min, mostly the sweep) |
| `pytest` on `test_documentation_prose.py`, `test_documentation_links.py`, `test_documentation_api.py` | 5,275 passed. The prose ledger has no stale or unjudged rows, so leaving `tests/prose-report.md` untouched is correct |
| `ruff check` and `mypy` on the changed modules; `ruff format --check src tests docs` | clean |
| `nochange.py`: in-sample, cross-fitted and restricted fits, plus a truncation curve, on main `5d34744c` and on the branch | every estimate, `off_grid_share`, propensity record, step count, outer fold labels and curve row is identical |
| `cf.py`: an end-to-end surface on the cross-fitted fit | 6 cells with no failure, `refit_folds="original"`; another seed reports `"redrawn"`; `rr_regimen` displacement equals the difference of log estimates |
| pickle round trip of a cross-fitted result | `FoldPlan` survives, and a refit under the plan reproduces every psi |
| `ties.py`, `tieid.py`: tie-uniform probes | see M1 |

I did not run `nox -s docs`. The link and API documentation tests pass, but run the docs build
before handoff, as CLAUDE.md asks.

## Design conformance

| item (rev 2) | verdict |
| --- | --- |
| Replay fits: $J + 1$ Cox fits on `[A, standardized L]`; censoring at $T - $ shift for event units; $\eta$ read through `linear_predictor` (`_simulated_confounding_continuous.py:263-304`) | as designed |
| Numerical check (`check_models`, `:307-353`): finite $\eta$, positive finite own-atom jump | as designed; T14g overflow test |
| Conditioning table (`observed_levels`, `:500-600`) | as designed. Censored units put every cause past $C$ and censoring on its jump. Event units draw the tied set, then put members on the jump and the rest past $u$. Censoring for event units uses `_after(left=True)`, i.e. past $\Lambda_{0c}(u^-)$ |
| Tied-set posterior (`_tied_sets`, `:449-497`) | matches the 4.3 formula. The bitmask order is the one T14d re-derives |
| $R_X$ conditioned on $k$'s sub-interval, with a rounding nudge read through the same `_tie_choice` arithmetic (`:560-590`) | correct: pointwise identity holds on 40,000 shared-atom draws (`tieid.py`). Unwitnessed (M1) |
| Additive levels and `nextafter` at atoms only (`_on_jump`, `:387-416`; `_after`, `:419-435`) | as designed |
| Censoring inverted at $A'$ via level $\times\, e^{\eta_c(A) - \eta_c(A')}$, untouched where $A' = A$ (`latent_draws`, `:626-678`) | correct. Levels sit on the baseline scale at $A$, so this is $E_c e^{-\eta_c(A')}$ (design m1) |
| Cell outcome, event-first ties, censoring at $\tau$, shares (`replay_cell`, `:681-760`) | as designed. `extended_share` is $T' > T$ over units, and `new_event_share` is over replayed events |
| Preflight (`_state`, `:1016-1050`) | as designed. It compares `time` and `cause_index`; `treatment` is trivially equal at $s = 0$ |
| Fold plan: recorded on every fit, used under the fit's own seed (`continuous_surface`, `:1134`), in sample included | as designed. No change without a plan (`nochange.py`) |
| Rows, `_estimand_candidates`, request rules, refusal | as designed (`assessment.py:5194-5203`, `5427-5454`, `5704-5708`; `_simulated_confounding_request.py:229-230`, `569-574`) |
| Survival-panel `outcome_family`, summary law, plot label and unit word | as designed (`_simulated_confounding_longitudinal.py:826-831`, `_summaries.py:1341-1350`, `vocabulary.py:4212-4221`, `_confounding.py:801-913`) |
| Sweep `must_run` on both continuous kinds | as designed |

**Can a registered study or saved artifact move?** No.

- No study or registry row reads a `SimulatedConfoundingResult`. The `outcome_family` uses under
  `tests/studies/` are TMLE configuration fields, not surface fields.
- The engine change is draw-for-draw neutral without a plan, so no continuous-time study moves.
- Saved continuous-time results from before this PR lack `_fold_plan`. Under the
  no-compatibility policy a surface or truncation curve on them fails with `AttributeError` after
  the `VersionMismatchWarning`. That is acceptable.

## Findings

### Medium

**M1. The conditioning of the cause-tie uniform $R_X$ has no witness**
(`_simulated_confounding_continuous.py:560-590`). CLAUDE.md requires a witness for a component
that can vanish at the truth. Delete the conditioning block and every test still passes.

- **T14d is blind to it by symmetry.** Patch `observed_levels` to return the raw tie row, and
  `_worst()` over every stratum and latent is $1.1 \times 10^{-16}$ (`ties.py`). With raw $R_X$,
  a unit observed with $k$ whose tied set holds $i$ is reassigned to $i$ with probability
  $h_i/(h_k + h_i)$. The reverse flow from units observed with $i$ has exactly the same mass, so
  the law is unchanged while the identity breaks.
- **The rounded fit never draws a tied set.** It has 27 times shared by both causes and 219 units
  at them, but jumps at n = 300 are small, and no unit's tied set has more than its own cause:
  0 units carry a conditioned tie uniform. The zero-cell check on that fit therefore never reaches
  the block.
- **Failure scenario.** A refactor drops or mis-indexes the conditioning, for example reading
  `sub[:k]` against another cause order. All 60 tests pass. On real data with day-rounded times
  and larger jumps, the preflight then fails every non-anchor cell. Worse, a bug that only
  mis-assigns some units would pass the preflight on light ties and silently relabel causes at
  zero strength.
- **Evidence the code is right today.** On T14d's step models at the shared atom 2, with
  20,000 units per observed cause, the zero-strength replay returns every unit's time and cause
  (2,943 and 2,986 conditioned uniforms). With the raw tie row, 1,606 and 1,349 units change
  cause (`tieid.py`).
- **Fix.** Add a pointwise test: on the T14d step models, observed $(u = 2, k)$ for each $k$,
  stratified uniforms, $\gamma = 0$, $A' = A$. Assert the replay equals the observation unit by
  unit and that some tied sets hold two causes. The mutation is the raw tie row, which must fail.
  Alternatively, add a real fit whose tied sets are drawn, for example times rounded to 1.0 with a
  short follow-up, and assert both that conditioned uniforms exist and that the preflight passes.

### Low

**L1. The preflight's failure path is untested** (`_simulated_confounding_continuous.py:1037-1050`).
Removing the preflight fails no test. Add a test that patches one stored level so the
zero-strength replay differs. Every non-anchor cell must then record the "package defect"
message, and the anchor must keep the original estimate.

**L2. The off-atom fallback in `_on_jump` is safe only at the last time, but its text says more**
(`:398-401`, `413-415`; `validation-methods.md` "A grouped baseline with no atom at the unit's
time draws the level past it, which is administrative censoring at the end of follow-up"). For a
fitted model the branch never fires, because `check_models` rejects a censored unit whose
censoring baseline has no atom at its time. Supplied models skip both the check and the preflight
(`_known_state`, `:1245-1251`). If such a unit sits at $C < \tau$, the fallback draws $C' > C$
at zero strength and silently changes the data. Restrict the fallback to $t = \tau$ and raise
otherwise, or run the preflight in `_known_state` too. Also scope the doc sentence to the last
time.

**L3. A failure while drawing levels aborts the surface instead of being recorded** (`_state`,
`:1016-1036`). `fit_replay_models` sits inside `try`, but `observed_levels` and the preflight do
not. An unforeseen numerical error there, such as an indexing edge in the nudge loop, raises from
`simulated_confounding` instead of becoming each cell's `ReplicationFailure`. Wrap both, as X91-C
does for a model that raises.

**L4. `refit` silently drops `_frozen_folds` when `_frozen_plan` is also passed**
(`survival/engine.py`, `refit`, `if plan is not None ... folds = plan.outer`). No caller passes
both today. Raise `ValueError` on both, so a later caller cannot get a split it did not ask for.

**L5. Update the design note for the anchor shares.** Rev 2 T14h says "the three shares are 0 at
the anchor". The code reports `None` there, and so do the docs and test
(`test_t14h_the_shares_vanish_at_zero_and_move_off_it`). Record deviation 2 in the note or the
PR body.

### Nits

- **n1.** The non-finite outcome-strength check (`:891-895`) is unreachable:
  `ConfounderStrengthGrid` already raises "must be finite", as the test itself shows. Keep it as
  defence, or drop it and name the grid rule in the docstring.
- **n2.** `validation-methods.md` calls the latent level $V_k$, while the code and design use $V$
  for the uniform and $E$ for the level. Rename to $E_k$, $E_c$ to match the design note.
- **n3.** The docs' cost and `refit_folds` text never says the frozen plan is skipped under an
  explicit other seed. It is said in the field docstring; one clause in the technical reference
  would help.
- **n4.** `BreslowHazard._cum` recomputes `np.cumsum` on every call: about $6J$ calls per cell.
  This is cheap at today's sizes, but `functools.cached_property` would do, since the dataclass is
  frozen.

## Deviations

| # | deviation | judgement |
| --- | --- | --- |
| 1 | The $S_c(T)$ mutation sits in T14d, not T14a | **Accept.** My rev-1 review was wrong here. With $S_c(T)$ an event unit's latent censoring moves strictly past $T$, the event still wins and the data are unchanged, so the zero-cell identity cannot see it. The censoring law at T14d's shared atom 3 does see it (`test_t14d_censoring_conditioned_past_the_event_time_fails_the_law`) |
| 2 | The anchor cell's shares are `None` | **Accept.** It matches the panel surface's anchor (`_simulated_confounding_longitudinal.py:743-755`), which also reuses the fit. The zero replay's shares are tested at 0. Update the design note (L5) |
| 3 | T14e splits by arm, with the law's coefficients raised (`arm=2.5`, `rate=3.0`) | **Accept.** Within an observed arm, a cause fit on $(L, U)$ is the design's fit on $(A, L, U)$. Within a perturbed arm, censoring on $(L, U)$ is correctly specified, because $A$ is a function of $(A', U)$ there. The raised coefficients give the mutations power at a fixed seed, and the correct construction stays below 4 |
| 4 | `ValueError` for non-finite strengths | **Accept**, but the check is unreachable (n1) |
| 5 | The `_on_jump` fallback for a grouped baseline with no atom at the unit's time | **Accept for the step-law tests.** T14d's observed outcome $(\tau, \text{censored})$ needs it, and there it is the exact posterior (censoring past the last atom). It is not an engine change: it lives in the replay module. It never fires on fitted models. Narrow it to $t = \tau$ (L2) |
| 6 | Links use the level-3 anchor `#simulated-common-cause-stress-surface` | **Accept.** `docs/conf.py:61` sets `myst_heading_anchors = 3`, so the level-4 heading has no anchor, and the link test passes |
| 7 | The X6 wording avoids "PR A" and says "X6 part (a)" | **Accept.** In `rows/X6/plan.md` PR A is part (a) (a1), and the survival-floor `DataError` removal ships in it (`rows/X6/progress.md`). A reader of the public roadmap's X6 (a) row will not see the floor named there, but the sentence is true |

## Before merge

M1 (one test), then L1 to L5 at the implementer's discretion: L1 and L2 are small and worth
doing. Run `nox -s docs`.
