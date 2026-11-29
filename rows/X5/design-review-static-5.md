# mediation-static (X5): pre-run design review, static 5

**Verdict: queue after fixes.** There are 0 blockers, 1 should-fix and 3 nits. The should-fix
changes text and the design test only. Nothing has to be re-run and no R moves.

Scope: worktree `/home/user/x5wt` at 11e45e9. I checked the fixes in `git diff 9058ca0..11e45e9`
and the code they touch, against guide/studies.md "Sizing" and "Red cells". The work was read
only. I ran one probe: a vectorized numpy copy of the two-stage rule, loading
`mediation_static_sizing.py` by file path with `-I`, with no `cleverly` import. It is at
`/tmp/claude-0/-home-user/4a7edf3f-3d3c-5cc4-85ed-186e0aa72b03/scratchpad/x5design5/sim.py`.
It uses 400,000 families per case.

## Previous items

| item | status |
| --- | --- |
| S1: a note admits a departure | **Resolved.** `ready()` now refuses any non-empty `calibration_flags` whatever `DIAGNOSED` holds. `needed` is `flagged` only, so a calibration key is always stale. The test asserts the refusal with a note present, and that the note is then stale. The `DIAGNOSED` comment and the module docstring agree. |
| S2: the Red-cells condition | **Resolved.** The `mediation_static` docstring and the `SCREEN_PASS` comment now state all three conditions of guide "Red cells" (interval contains 1, coverage consistent with 0.95, no defect found). Any other red row is a defect suspect. |
| N1: the coverage zone | **Resolved in the rule, but it exposes S1 below.** `followup_laws` adds the zone `Z99*sd < abs(cov-0.95) <= z*sd`, with sd = sqrt(0.95*0.05/draws). Recomputed: 0.00888 to 0.01227 at 4,000 draws (z = 3.5603 over 27 rows), which matches 0.0089 to 0.0123. The test values 0.94 (zone) and 0.935 (confirmed) sit on the correct sides, and each one fails if the coverage clause is dropped. |
| N2: the 16k bootstrap tag | **Resolved.** The test calls `stream_seed(study.STUDY, tag, "S", "iie")`, which is the same signature `_calibration_row` uses, and the three roots are distinct. |
| N3: the uncalled follow-up warning | **Resolved.** `_calibration_outcome` warns about stage-2 laws that are not in `followup`. It ignores them, and their refusals still count. The test covers it. |

## Should-fix

### S1. The declared ready() pass rates come from a simulation that holds coverage at exactly 0.95

**Evidence.**

- The docstring says `ready()` passes "about 0.99 of clean families, and 0.51, 0.20 and 0.04"
  with one row at true SE ratio 0.97, 0.96 or 0.95. It also says "the design test simulates
  the rule".
- `test_ready_passes_at_the_reviewed_rates_on_the_two_stage_rule` builds every
  `CalibrationPilot` with `coverage=0.95`. Neither coverage leg is ever exercised: the
  family-wise coverage departure, which predates this change, and the new coverage zone.
- My probe reproduces the test's model: 0.989 / 0.505 / 0.197 / 0.042.
- A row whose SE is too small also under-covers. Its coverage is about 2Phi(1.96 r) - 1:
  - 0.9427 at r = 0.97 (0.0073 off 0.95);
  - 0.9401 at r = 0.96 (0.0099 off, inside the new zone);
  - 0.9374 at r = 0.95 (0.0126 off, beyond the 0.0123 family-wise band).
- I added binomial coverage noise with within-law correlation 0.5. I used two values for the
  within-row correlation between the SE-ratio error and the coverage error: 0, and 0.7. The
  second is about what the shared empirical SD implies.

| truth at S_iie | declared (coverage fixed) | coverage modeled, rho 0 | coverage modeled, rho 0.7 | coverage modeled, rule before N1 (rho 0 / 0.7) |
| --- | --- | --- | --- | --- |
| clean | 0.989 | 0.976 | 0.978 | 0.979 / 0.980 |
| 0.97 | 0.505 | 0.320 | 0.426 | 0.455 / 0.495 |
| 0.96 | 0.197 | 0.070 | 0.144 | 0.147 / 0.192 |
| 0.95 | 0.042 | 0.005 | 0.025 | 0.019 / 0.040 |

**What the probe shows.**

- On clean families the pass drops from 0.989 to about 0.977. Most of that drop comes from the
  family-wise coverage band that was already there. The zone itself costs about 0.002 to 0.003.
  The clean pass is still above the guide's 0.95 family floor.
- On a bad row the zone adds real power: 0.97 passes 0.32 to 0.43, not 0.51.
- The chance that a clean family owes at least one 12,000-draw follow-up rises from 0.19 to
  0.31 to 0.35.
- So the declared numbers describe the SE-ratio leg alone. The real rule refuses more, which is
  the safe direction. No gate passes for a wrong reason and nothing has to be re-run. But the
  docstring declares rates that the rule does not have, and it says a simulation backs them.
- Every modeled number is optimistic for a bad row: variation in the per-draw SE lowers coverage
  below 2Phi(1.96 r) - 1. They are pessimistic for a clean row only if its true coverage is
  below 0.95.

**Smallest fix.** Pick one:

- **(a)** Model coverage in the simulation, as `2*Phi(1.96*truth) - 1` plus correlated binomial
  noise. Declare rho 0 and rho 0.7 as the bracket, and update the docstring to the bracket:
  about 0.98 clean, and 0.32 to 0.43, 0.07 to 0.14 and 0.005 to 0.025. Also state the clean
  follow-up rate of about 0.3, for the budget.
- **(b)** Keep the test and reword the docstring. It would say that the rates are for the
  SE-ratio leg with coverage held at 0.95, that the coverage legs lower each one (clean to about
  0.98), and that a clean family owes a follow-up about 0.2 to 0.35 of the time.

(a) is preferred, because the docstring says "the design test simulates the rule".

## Nits

- **N1. Stale follow-up trigger.** The `_calibration_outcome` docstring
  (`tests/studies/mediation_static_pilot.py:605-610`) still names only "a row whose per-row 99%
  interval alone excludes 1" as owing the follow-up. Add the coverage zone.
- **N2. Stale helper docstring.** `_calibration_key` is still documented as "A calibration
  row's `DIAGNOSED` key". Under the new rule such a key in `DIAGNOSED` is always stale. Call it
  the flag key.
- **N3. Hard-coded tags in the seed test.** The test hard-codes the three bootstrap tag
  strings, so renaming a tag in `summarize_calibration` or `estimate` would go unnoticed.
  Module constants shared by the pilot and the test would close that. This is optional.

No other problem was found in the touched code. `ready()`'s staleness logic, the warning's
condition and the coverage-zone boundaries (`<` and `<=` against `departures`' `>`) are
consistent with each other.

## Remediation (2026-11-29, commit 875a173, x5-design2 worktree fast-forwarded onto the branch)

| item | resolution | where |
| --- | --- | --- |
| S1 coverage held at 0.95 | Option (a). `simulate_ready` draws each row's coverage at 2Φ(1.96r) − 1 plus binomial-scale noise, with within-law correlation 0.5 and a within-row ratio-coverage correlation ρ, and passes both legs through `sizing.calibration_decision`. Declared at ρ = 0.5 (`CALIBRATION_READY_PASS`), with the bracket from 40,000 sims at ρ = 0 / 0.7: clean 0.978 (0.978 / 0.980), S iie 0.97 → 0.388 (0.322 / 0.426), 0.96 → 0.120 (0.069 / 0.145), 0.95 → 0.018 (0.006 / 0.025). Clean follow-up rate 0.33 (0.347 / 0.312, `CALIBRATION_CLEAN_FOLLOWUP`). These match your probe. The docstring states the rates, the bracket, that they are optimistic for a bad row, and the follow-up rate for the budget. The test asserts the ρ = 0.5 rates within 0.01 (20,000 sims each) and the follow-up rate within 0.02 | `tests/unit/test_mediation_static_design.py::simulate_ready`, `mediation_static` docstring and constants |
| N1 stale trigger text | Fixed. The `_calibration_outcome` docstring now names both zones and the coverage departure | pilot |
| N2 `_calibration_key` | Fixed. The docstring now calls it the flag key in `calibration_flags` | pilot |
| N3 hard-coded tags | Fixed. `pilot.BOOTSTRAP_TAGS` holds the three roots by stage. The summaries use it, and the seed test reads it and checks it is disjoint from the streams | pilot, seed test |

Checks: design test and gate modules: 1,482 passed, 3 skipped.
