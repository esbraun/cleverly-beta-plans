# X21 plan rev 3.7: adversarial review

**Verdict: amend then implement.** None of the findings blocks the plan. Four majors need text
changes before C1 starts. None of the four changes the estimator design.

| severity | count |
| --- | --- |
| blocker | 0 |
| major | 4 |
| minor | 8 |
| nit | 9 |

Base: `/home/user/cleverly-tmle` main `01d85381` (branch `claude/project-thread-alognj`). Probes
are in `/tmp/claude-0/x21/review-scratch/` (`probe_m5.py`, `probe_m7.py`, `probe_m12.py`,
`probe_w1.py`). Each probe runs as `.venv/bin/python <file>` from the repository root in under 10 s.
The findings quote their outputs.

## Verified plan claims

| claim (plan location) | verdict |
| --- | --- |
| A1: `STATUS_RECORDS` at `_inference_status.py:226`, `StatusRecord` 137-219 | true |
| A2: `estimated_weight_plugin` is `interval="shown"` (295-330) | true; see minor 2 for the 2.5 consequence |
| A3: RM42b `point_key`/`is_covered_by`/`classify_key` semantics | true (`_support.py:323, 475, 892`) |
| A4: `CapabilityError` needs `reason=`; non-declaration refusals need an alternative | true (`exceptions.py`, `_refusal.py`) |
| A5: `KNOWN_TREATMENT_DELTA_REFUSAL` at `data/known_mechanism.py:105`, `INVALID_DECLARATION` | true |
| A6: method tuple at `composite.py:538`; `cross_fit` branch 557-578 | true; the known-treatment return (546-547) precedes it |
| A7: F21 holds only cross-fitted DRTMLE; X53 (c) holds cross-fitted TMLE | true, but F21's recorded reason is now term [B] (major 3) |
| A8: `SHORTCUTS` holds group shortcuts | true |
| A9: `available_methods` fixed tuple 4183-4217 | true; the A1 grep misses `study.py:3350-3384` (nit 4) |
| A10: `TMLE.__init__` 980-1032 keyword list | true; it has no `shift`/`shifts` keyword (minor 5) |
| A11-A12: `RESTRICTION_TEMPLATE`, `point_option_conditions` group A | true |
| A13: `_resolve_estimands_for_data` at 2252 with the natural-course contract | true |
| A14: `_preflight_fit_configuration` at 1687 | true |
| A15: `cross_fit_companion` `constant_folds` branch | true; `reduced.py:832` `_reduced_column` has no `constant_folds` parameter (nit 5) |
| A16: `pending_reference` needs `pending_reason` and `comparison` (`registry.py:192`) | true |
| A17: `PhaseResult` (96), `fit_replicates` (452), `FAILURE_BOUND = 0.01` | partly: `failure_bound` is a per-implementation `Mapping` in [0, 0.05], no shared constant (nit 1) |
| A18: `inference.md` status columns; table in precedence order | true (`test_inference_status_registry.py:40-54`) |
| A19: `data/weighting.py:122-130, 655-670` stale withheld text | true |
| A20: `BASELINE_POINT_REFUSAL` (`methods.py:110`) is `API_REDIRECTION` naming three methods | true |
| A21: no `### X36.` heading yet | true; the status-record test requires it (`^#{2,4} X36\. `) |
| anchor map, other rows | true, except `FixedFoldDRTMLE` at `canonical_drtmle.py:219` (not 216) and the `docs/hard-stop-review.md` path (nit 3) |
| R20 coverage: a declared `missing_treatment` with a known `g` hits `KNOWN_TREATMENT_DELTA_REFUSAL` | true (`composite.py:546-547`) |
| 3.6: nothing gating reads R; `reference=None` runs no R process | true (`regenerate.py:835-843`) |
| 2.1: Targeting/X33 fields are refused by the shipped point path | true (`methods.py:1057` `estimator_kwargs`) |
| 2.9 family classifications (P5 vs P6 by `Stochastic`) | true (`_support.py:456`) |
| 3.6: the follow-up "regenerates only the comparator columns" | **false** (major 2) |
| 3.6: M5, M7, M9, M12 keep a Python witness that fails them | **false** (major 1) |
| 2.2/Q14/Q21/E2: the cross-fitted composite is "outside F21" | **unsupported as written** (major 3) |
| 2.9: no two point rows cover one fit | **false** (major 4) |

## Findings

### 1. MAJOR: the 3.6 R-free mutation coverage does not hold for M5, M7, M9 and M12

Evidence:

- W1 and W4 assert an identity that holds at any solved score. The identity cannot tell which `Qr`
  produced it. `probe_w1.py` output on the 3.1 support:
  `correct ... psi=0.403925629685 W1 identity residual=-3.02e-15`;
  `M5 (no refit) psi=0.404029135264 residual=-1.67e-15`;
  `M9 (Qr on W, refit) psi=0.429377046125 residual=-5.77e-15`.
  W1 therefore passes under M5 and M9, and W4 does the same for M9 (plan 3.3 lines 937, 941).
- The plan specifies a saturated `Qr` for W1. With a saturated `Qr` the refit is a no-op.
  `probe_m5.py`: `population saturated: ... diff=0.000e+00`;
  `population glm: psi refit=0.403925629684523 no-refit=0.404029135264276 diff=-1.035e-04`;
  `sample glm: diff=-1.432e-04`. Only a non-saturated `Qr` separates M5 from the correct loop.
- M7 is an equivalent mutant. An unrecorded `A` is NaN (`causal_data.py:1019-1022`), so
  `1{A = a}` is already 0 on those rows. `probe_m7.py`: `unrecorded codes: [nan]`;
  `arm 0.0 indicator differs when Delta_A dropped: 0`; `arm 1.0 ...: 0`.
- W11 ("`Qr` equals the arm mean") passes under M12 with a GLM learner, because a GLM on a
  constant design returns the mean. `probe_m12.py`:
  `GLM on constant design: max |pred - mean| = 1.1102230246251565e-16`.

Remediation (plan 3.2, 3.3, 3.6):

- Add a W1b finite-sample witness with a GLM `Qr`. The test refits `Qr~` with its own IRLS after
  each step and compares the converged `psi`. Use a tolerance of 1e-7; the M5 gap is about 1e-4.
- Make W1 and W4 compare against a test-side `Qr~` and `psi`, not only the score identity. Name
  W1b and the new W1/W4 check as the witnesses for M3, M5 and M9.
- Redefine M7 to a mutation that can change the answer. Examples: drop the `P(Delta_A | W)`
  factor of the composite mechanism, or impute the unrecorded `A` to an arm code before the
  indicator.
- W11 uses a spy learner and asserts zero fit calls plus the `constant_design` record. M12 then
  fails W11 by the fit count.

### 2. MAJOR: the follow-up cannot "regenerate only the comparator columns"

Evidence:

- `tests/canonical/regenerate.py:835-843, 1413-1416` allows `--reuse-subject` only when
  `reference is None`. Adding `"drtmle"` as `reference` reruns the Python phase.
- `docs/development/method-benchmarking.md:274-277, 496-513` states the procedure: "add the
  comparator | Move the name ... and regenerate the study with its reference".
- `tests/studies/evidence/seeds.py:26-37`: `replicate_seed` uses `scenarios.index(owner)`. A
  paired scenario inserted before a gate scenario moves that scenario's seeds.
- The 3.6 budget moves "the paired scenarios' Python fits" to the follow-up but omits the
  rerun of about 23,000 gate fit-equivalents.

Remediation (choose one and write it in 3.6 and D-checklist):

- (a) Append the paired scenarios after every gate scenario. The follow-up reruns the whole study,
  checks that each gate row equals the committed artifact bit for bit, and treats any difference
  as a declared rerun of that verdict. Budget the full rerun (1.9 to 9.6 CPU-hours more).
- (b) Recommended: put the pairing in a separate study slug (`adaptive-iptw-pairing`) with
  `reference="drtmle"`. The gate study keeps `pending_reference` until the owner retires it, or
  the plan states how the gate label changes. No gate verdict is drawn again.

### 3. MAJOR: the F21 reasoning in 2.2, Q14, Q21 and the E2 sentence is stale

Evidence:

- `docs/roadmap.md:2207-2224` (F21) now records its DRTMLE reason as "the package's own argument
  for the cross-fitted DR-TMLE leaves the pooled reduced cross-fit term [B] open".
- `docs/technical-reference/hard-stop-review.md:110-116` keeps F21 (d) "asymptotic" on term [B].
- `docs/technical-reference/dr-tmle/targeting.md:200-258`: "(S) is the open condition".
- The AdaptiveIPTW cross-fitted composite (scope S5) pools the same reduced regression. It
  inherits the open [B] and (S). Plan line 530 ("outside F21's hard stop") and checklist line
  1438 ("cross-fits the composite outside F21") give no argument that closes [B].

Remediation: rewrite the sentence. The cross-fitted composite keys share F21's open term [B].
AdaptiveIPTW reports a point estimate only there, and point consistency does not need
`[B] = o_P(n^{-1/2})`. Cite X53 (c) only for the composite mechanism. Add a support-row limit
that names term [B].

### 4. MAJOR: two 2.9 point rows cover the same fit

Evidence: `AI.points_composite` (plan 859: P1, binary, missing outcome, stacked) and
`AI.points_natural_course` (plan 862: P1 and P4, missing outcome, cross-fitted) share family P1
and every non-family axis on a cross-fitted binary missing-outcome fit. `is_covered_by`
(`_support.py:323`) matches both, `classify_key` (`_support.py:892`) raises `RuntimeError`, and
`test_no_two_point_rows_cover_the_same_fit` (`tests/unit/test_support_rows.py:88-95`) fails.

Remediation: merge the two rows with `merge_rows`, or remove P1 from the natural-course row and
let the composite row cover P1. State which cells license the merged row.

### 5. MINOR: `AI.known_arms` licenses `band` under `one_step`

There is no `one_step` cell in `simultaneous_coverage/known_band`. Give the row kinds per form,
or split the row by form.

### 6. MINOR: the 2.5 `estimated_weight_plugin` bullet is stale

The bullet says "the rest of this bullet stands". The rest opens with "reports no confidence
interval". A shown reason must not contain "no confidence interval"
(`tests/unit/test_inference_status_registry.py`, `SHOWN` at 54). Write the exact one-clause
addition to the shipped reason instead.

### 7. MINOR: the `estimated_mechanism_plugin` alternative names only a known mechanism

The precedent withheld records name an estimator that gives an interval. Add "or fit tmle or
drtmle for an interval" to the alternative.

### 8. MINOR: R1, R2b and R3 codes do not match their texts

The plan codes them `API_REDIRECTION`. Their texts say the result is "not derived". RM42 states
that `API_REDIRECTION` "does not mark a missing capability". The precedents are
`IMPLEMENTATION_GAP` to F5 (`ctmle.py:1096` `_DISCRETE_TREATMENT_REFUSAL`; DRTMLE axis refusals).
Reword the texts as redirections ("use tmle"), or recode to `IMPLEMENTATION_GAP` with an owner.

### 9. MINOR: R1 and the 2.1 inventory name keywords that do not exist

- TMLE has no `shift=` keyword. Shifts are `policies=[Shift(...)]` (`interventions/policy.py:269`).
- The R1 alternative suggests `incremental=`. TMLE refuses `incremental` for a continuous
  treatment (`refuse_continuous_tilt`).
- The inventory lists a `shifts` keyword that no estimator has.
- R1 should test `treatment_kind != "discrete"`. A vector dose otherwise raises a generic error
  from `is_continuous_treatment`.

### 10. MINOR: 2.7 owners and placement

- The owners for `missingness`, `tipping_gamma`, `truncation_curve` and `refute` are still unset.
  The text says "A1 sets the others", but A1 is done.
- The refusals must also live in the operation functions. The `sensitivity/omitted_variable.py`
  fit-wide rules key on `fitted_method == "drtmle"` only, so a direct call on an AdaptiveIPTW fit
  passes them. `assessment._method_gated` covers only the `assess` route.
- R10 needs a new X55 part. X55 (a)-(c) (`roadmap.md:1270`) cover no AdaptiveIPTW case.

### 11. MINOR: R20 trigger names a keyword AdaptiveIPTW does not take

The R20 trigger uses `randomized=True`. It is not an AdaptiveIPTW keyword. Use a known `g` with
a declared `missing_treatment`, the path that reaches `composite.py:546-547`.

### 12. MINOR: stale checklist and 3.5 text after the 3.6 split

- D2 runs "all three phases"; the gate runs one.
- D3 records "paired keys from D2a"; D4 records the "Python-R `Qr` metric". Both are follow-up.
- The 3.5 paired row says "the first 800 of an `R_CAL` cell" (plan 1150). 3.6 moves cross-fitted
  pairing to dedicated scenarios.
- 3.5 says the follow-up "records the new runner hashes in `reference_sha256`, which the gate
  checks" (plan 1023). A pending manifest has an empty `reference_sha256`. Say when it is filled.

### Nits

1. `failure_bound` is a `Mapping` keyed by implementation (`registry.py`). `FAILURE_BOUND` is not
   a shared constant. Write `failure_bound={"adaptive_iptw": 0.01}`.
2. `fit()` takes `treatment_covariates=`; `treatment_adjustment` is the study API name. W13 should
   use the name of the surface it calls.
3. The path is `docs/technical-reference/hard-stop-review.md`, not `docs/hard-stop-review.md`.
4. `study.py:3350-3384` `_variant_roadmap` indexes `{"drtmle": "X50", "collaborative_tmle":
   "X51"}[method]`. A new method raises `KeyError` there. Add it to the A1 site list.
5. `_reduced_column` (`reduced.py:832`) needs a `constant_folds` pass-through that defaults to None.
6. `density_bins` is silently ignored on arm-coded TMLE fits (only a `< 3` check at
   `tmle.py:1247`). Refuse it in R13 for AdaptiveIPTW.
7. `_inference_status(self, data)` takes no estimands argument. The 2.5 hook text assumes one.
8. `FixedFoldDRTMLE` is at `canonical_drtmle.py:219`.
9. D1 should name the `modules=` provenance list, which `tests/unit/test_study_provenance.py`
   checks for completeness.

## Checks

| check | result |
| --- | --- |
| 1 code claims | findings 3, 9, nits 2-8; the rest verified (table above) |
| 2 status and support rows | findings 4, 5, 6, 7 |
| 3 refusal codes, owners, R20 coverage | findings 8, 9, 10, 11; R20 coverage: no finding |
| 4 Python gate | finding 1; "nothing gating reads R": no finding |
| 5 Targeting and keyword surface | finding 9, nit 6; Targeting/X33 refusal on the point path: no finding |
| 6 study-harness conventions | finding 2, finding 12, nits 1 and 9; `pending_reference` registration: no finding |
| 7 Q26-Q31 | below |

## Answers to Q26-Q31

- **Q26**: Put R8 and R9 in a new AdaptiveIPTW part of X61. Do not overload X36. Give R16 and R17
  their own headed item if they stay. Put `refute` in a new X67 part (X67 has no estimator-adapter
  part). Put the omitted-variable surfaces in a new X65 part, or make them `API_REDIRECTION` to
  TMLE. `simulated_confounding` fits X66 (e). R10 needs a new X55 part.
- **Q27**: Settled; keep R17. Record that main's RM42 rule (`scope-and-refusals.md:243-247`)
  would run a computed study gap as experimental. Lift R16 and R17 if the owner reopens it.
- **Q28**: Keep the per-fit status. Record the per-parameter form as an X36 option.
- **Q29**: Adopt with zero extra fits. Design item 4 covers the added rows. The row then also
  licenses `derived` for P2.
- **Q30**: Leave `SDR_POINT_REFUSAL` and the `gcomp`/`gformula` texts. For the `ipw` point
  refusal, name `adaptive_iptw` as the point-treatment IPW point estimate, since the refused
  request is an IPW point.
- **Q31**: Agree; main's D rows name no learners (`_support_rows.py:805`). Add a limit that a
  selecting `Qr` learner under `cross_fit` is outside (E)/(S), and that no cell ran the default
  super learner `Qr`.
