# External follow-up audit findings

- Auditor: Codex, historical replays R
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none here
- Machine: source reading only. Worker record due with the pilot.
- Time spent: design checkpoint, R

## Summary

This is a design checkpoint for the two statistical replays left outside
[R-policy](R-policy.md). No draws have been read for this follow-up. The
[excluded pilot](briefs/R-dose-pilot.md) checks that historical inputs and
new targeting diagnostics work together. The [proposed main](briefs/R-dose-main.md)
separates the old witnesses from any independent evidence. Historical and
registered numbers below describe earlier work only.

## Regression of earlier fixes

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| [X158-F2](../library-audit-2026-12-06/findings/X158-F2.md) | Open. Compare empirical spread, average reported SE and bias on the integral target for both historical nuisance settings. | Open. Move only the middle breakpoint from 2.5 to 1.55. Compare the three oracle grids on common draws. | — |
| [X158-F6](../library-audit-2026-12-06/findings/X158-F6.md) | Open. Measure pointwise coverage, signed bias and paired one-step gap by actual label on the two alarm cells and the contrast cell. | Open. Reduce only the coefficient of W1 in the treatment mean from 0.6 to 0.5. This improves overlap in the tail without changing the target. | — |

### Source record

Paths below use [the archived X158 evidence directory](../library-audit-2026-12-06/evidence/X158/).
The [pilot](probes/R/dose.py) verifies the two imported plans blobs by Git object ID.

- [p06_cmsm.py](../library-audit-2026-12-06/evidence/X158/probes/p06_cmsm.py),
  blob `fab311cec77eb0dbea275cc74f1c05d354afe88b`, and p06_read.py give
  the F2 calls, seeding and reads. Use the exact clipped sampler in
  `probes/common.py`, blob `a014e0ab861e63743b5021ffe91c0ed4ae4acec9`.
  Its clipping puts atoms outside the integration window. Keep them to
  reproduce the input. Do not generalize the result to declared mixed
  measures. A1's OracleQ uses the same regression and column order.
  The library diff from 4e57880a to the pin in `tests/studies/dose_response.py`
  changes prose only. Read its unchanged hazard_learner(2). Replace the
  old simulated truth and 4,001-point grid with deterministic integration.
- [A1 Rev 9](../library-audit-2026-12-06/evidence/X158/studies/A1-plan.md)
  and [driver](../library-audit-2026-12-06/evidence/X158/studies/a1/driver.py)
  specify the F6 fits. Import `studies/a1/law.py`, blob
  `9471724237e5e48d7e1893014b8ebd7723ccfa11`. Its contrast sampler
  and oracles read `tests/studies/dose_response_law.py`, whose only change
  since 192fddd6 is the expected_kish docstring. A1's driver requires
  192fddd6 and calls a retired target_pair signature. Leave it untouched.
  Use the current signature at `src/cleverly/dose_response.py:682–758`,
  keeping the paired *uncapped* one-step of A1. The public estimator caps
  the score and influence residual. Its pair classification uses node Kish
  and window size at `src/cleverly/estimators/dose_response.py:1998–2041`.
  Observe the nuisance return once per process-local fit, then restore the
  function. Both above- and below-floor pairs issue intervals. Verify ci and
  std_error against plugin_interval and plugin_std_error. Record issuance
  and support separately. A below-floor estimate should be experimental.
- The [prior A1 reading](../library-audit-2026-12-06/evidence/X158/studies/a1/results/reading.txt)
  used 4,000 draws in each of the three cited cells. G1 supported coverage
  ranged from 0.760 to 0.897. The
  [fix acceptance](../library-audit-2026-12-06/evidence/X158/fixes/F6/acceptance/results.md)
  used other draws and a wider grid. At 2,000 rows its dose 4 pairs
  had no supported fits. Do not interpret an absent supported subset
  as success for the interval.

### Pinned evidence and expectations

- `docs/technical-reference/msm-projections.md:48–73` defines a uniform
  interval projection for this call. Extra doses are breakpoints. The
  corresponding T16 rows at `src/cleverly/_support_rows.py:596–654`
  concern stratified fits, with the calibration measured using the
  interval-normal hazard. For example the marginal identity slope in
  `tests/canonical/npcausal_stratified_incremental/properties.csv:86–87`
  had coverage 0.9505 and SE ratio 0.9953, versus 0.83825 and 0.7089
  in the noise control. Expect the historical unstratified cross-fitted
  MSM to be experimental. A spread mismatch here cannot by itself
  establish a supported interval failure.
- `docs/technical-reference/dose-response.md:319–345,369–394` describes
  the default 60 floor and documents 0.925–0.94 coverage in some heavy
  tails. Expect above-floor logistic pairs to issue supported intervals,
  below-floor pairs to carry experimental low_dose_support_plugin and
  a warning. Inspect paired results separately from the band. The
  registered declaration at `tests/studies/dose_response.py:12–46`
  uses learned sieves, its own sizes and grids. The pin's
  `tests/canonical/dose_response/pair-support.csv` reports 0.9367 over
  2,354 above-floor tail fits and 0.9332 over 1,646 below-floor fits.
  The dose reference still quotes the pre-fix registered run.

## Findings

### R-103: The dose support page quotes the previous estimator's registered coverage

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** DOCS
- **Component:** DoseResponseTMLE, support floor
- **Location:** [Support](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/dose-response.md#L336-L345)

**What is wrong.** The reference introduces a historical pilot and then
says “The registered run repeats both readings.” Its registered numbers
match the previous estimator and label exactly to the printed precision.
The distinction between the pilot and registered run is explicit. The
change of registered run is left implicit.

**Why it is wrong.** [The committed split by floor](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/tests/canonical/dose_response/pair-support.csv#L27-L34)
has different denominators and coverage. The reference reports 3 of 4,000
stratified fits below the floor. The current file has zero. The tail cell's
ordering across the floor has also changed.

**Reproduction.** At the pin, read the committed records without running
the study. Include the second revision where its history is available.

~~~bash
for rev in e42b72ba6b8aea7dde178f4c02ab8eb85654a62e 192fddd6; do
    git show "$rev":tests/canonical/dose_response/pair-support.csv |
        grep -E '^tail,|^strata,.*0[.]25.*V=1'
done
~~~

| Pair and group | Reference and 192fddd6, count and coverage | Pin, count and coverage |
| --- | --- | --- |
| (1,0.25), V=1, above floor | 3,997, 0.921 | 4,000, 0.927 |
| (0.5,0.4), tail, above floor | 3,350, 0.922 | 2,354, 0.937 |
| (0.5,0.4), tail, below floor | 650, 0.948 | 1,646, 0.933 |

Counts in the historical column come from its CSV. The discrepancy is
which records the text describes. No difference in underlying performance
is inferred from the rounded figures.

**Impact.** A reader checking the current label can attribute the previous
floor's tail split to the new one and overstate how often fits qualify.

**Suggested fix.** Date the previous run and link the current split, or
replace the registered figures with the current CSV counts and rates.

**Related.** X158-F6. This documentation issue is separate from the
pending statistical regression check.

## Coverage

The requested F2 command is the oracle three-dose 42-draw run. Additional
historical cells cover the misspecified logistic Q and 41-dose grid
(the exact decimal formatting of those 41 doses is unavailable). The
old five-dose smoke used a different range and is outside this replay.
For A1 the original diagnostic charter also included weaker density,
linear fluctuation, twin, dial, n = 1,000, true-density contrasts and
tail attribution. Those are outside the three direct coverage witnesses.
The A1 run as a whole cost about 21 core-hours per
[its budget](../library-audit-2026-12-06/evidence/X158/studies/a1/runtime.md)
and cannot fit one seven-worker probe. None of the registered study
drivers, acceptance runs or historical fit artifacts are regenerated.
Pilot or related unit-test activity cannot close these IDs.
