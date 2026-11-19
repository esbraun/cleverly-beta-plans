# Fix-9 design review 3: the declaration of `mtp-density-tails` at ec11f81f

I reviewed cleverly-tmle `claude/project-thread-3rxpsh` at `ec11f81f`, which is merged with main. I
also read the frozen readings at `5cbec8f1` and the block reading at `c258b9be`. On the plans side I
read plan.md rev 3.6, progress.md, impl-review-3/4/5.md and `probes/set-c/`. All work ran in
`git archive` copies in the scratchpad, and the main checkout was not touched. Probes and their
outputs are in `probes/design-review-3/` (see its `README.txt`). Nothing was committed.

## Verdict

**No-go as the branch stands. It becomes a go once B1 is fixed, and that fix needs no new pilot.**
The pilot, the stops, the frozen readings and the parts all follow from the committed rows under the
declared rules. No gate was eased and nothing was tuned on data. The one blocker came in with the
merge: main's PR 3 changed the shipped interval. Every gated calibration cell's coverage leg now
reads that new interval, but the frozen readings and the declaration text still describe the
symmetric Wald interval. The effect is small everywhere except law C, and it moves no stop.

Targeted tests on the `ec11f81f` copy all pass:

| run | result |
| --- | --- |
| `test_mtp_density_tails_study_design.py` + `test_study_provenance.py` | 221 passed, 1 skipped (`readings.json` comes after the run) |
| `tests/canonical/property_differential.py -k mtp_density_tails` | 81 passed |
| `test_method_evidence.py -k "TestDeclaredRules or TestPropertyDifferential"` | 10 passed |
| `test_asymmetric_audit.py`, the screen-membership, mover-flip and awaiting-refits tests | 3 passed |

## Blocking

**B1. After the merge, the coverage leg reads the skew-widened t and MOVER intervals, not the
symmetric interval the pilot read.**

Main's PR 3 changed what `ParameterEstimate.ci` returns:

- For an unclustered continuous-outcome point estimate it is now the skew-widened t. The
  `interval_scale` is `skew_t`, with df about 950 to 1,150 and acceleration about -2e-4 at
  n = 2,000.
- The longitudinal contrast `ate_regimen[up vs natural]` now takes correlated MOVER on the
  range-logit arms.

`git grep skew_t` finds nothing at `5cbec8f1`, so this arrived in the merge. The study code was not
edited, but the meaning of its rows changed:

- `_covered` (`mtp_density_tails_properties.py:418`), the longitudinal rows (`:469`) and the
  primaries (`canonical_mtp_density_tails.py:267`) all read `fitted.ci`. Every gated calibration and
  density-DR cell's coverage leg is therefore now the shipped asymmetric interval.
- The controls and the pre-fix row still form a symmetric interval at `CRITICAL` themselves.
- The design test's `pooled_calibration` recomputes coverage "at the symmetric interval". The
  frozen readings and the pilot's `covered` column were written by pre-merge code.

So the frozen readings no longer describe the declared run's coverage gate, and neither the
regenerate.py docstring nor the plan says which interval the gate reads.

The merge's own check compared only estimate, SE and ratio error, and those are bit-identical. That
is why this was missed.

I measured the effect on the pilot seeds (`ci_full.py`, `ci_clf.py`, `ci_long.py`):

| arm (draws at the stop) | coverage, symmetric to shipped | draws that flip | shipped half-width / symmetric (median, max) |
| --- | --- | --- | --- |
| density G (1,200) | 0.9483 to 0.9483 | 0 | low 1.001, 1.033; high 1.003, 1.011 |
| density T (800) | 0.9437 to 0.9437 | 0 | low 1.001, 1.007; high 1.004, 1.010 |
| **density C (1,200)** | **0.9592 to 0.9633** | **5** | **low 1.080, 1.218**; high 1.018, 1.056 |
| DR G (400) | 0.9425 to 0.9450 | 1 | low 1.007, 1.057 |
| DR T (800) | 0.9475 to 0.9475 | 0 | low 1.003, 1.014 |
| classifier G, T (5 draws each) | no flip | 0 | 1.001 to 1.006 |
| `LTMLE` contrast (2 draws, MOVER) | no flip | 0 | 0.994 to 1.004 |

For the slow arms, only 2 (classifier G), 1 (T), 3 (`LTMLE`) and 0 (`SDR`) pilot draws lie within
1% of the 1.96 boundary, so at most that many could flip. No stop moves. C's plug-in goes from
0.989 to 0.982 and stays at target.

The real change is on C. Its far cluster skews the influence curve, so the shipped interval
widens the lower side by 8% at the median. C's coverage near 0.963 puts its coverage clause at
about 0.990 rather than the "1 to 1e-13 near 0.95" that `arm_pass` assumes. With C entered at its
coverage leg, the whole-study figure falls from 0.934 to about 0.925. That still clears 0.90.

**Fix (no new pilot):**

1. Declare which interval the coverage leg reads, in regenerate.py, the plan (rev 3.7) and
   study-cells. I recommend the shipped interval, since that is what the docs claim and what the
   run already computes. Name the symmetric exceptions: the shrunken-SE and noise controls, and
   the pre-fix row.
2. Have `pooled_calibration` read coverage at the shipped interval. The density and DR pilot arms
   can be refitted in about two minutes. For classifier G and T, `LTMLE` and `SDR`, either store
   the shipped limits or keep the boundary-count bound above as the stated reading.
3. Recompute `FROZEN_PILOT` and the whole-study figure. I recommend entering C's coverage leg
   instead of 0.9975.

If the coordinator would rather gate the symmetric interval, the same declaration has to say so and
explain why the evidence is not about the shipped interval. That framing is weaker.

## Answers to checks 1 to 7

**(1) `calibration_stop` is faithful to rev 3.5, and the blocks run ahead bias nothing.** The rule
does four things in order:

- It reads 0:400, then 0:800, and so on.
- It stops at the first block where the plug-in reaches 0.90 (target).
- Below 0.90 it stops at a confirmed departure.
- Otherwise it stops at the cap after three extensions.

Each replicate's seed depends only on its index, so reading a prefix of a longer committed run gives
exactly the rows a sequential run would have given. Running blocks ahead cannot change a stop, and
`test_draws_past_the_extension_stop_change_nothing` pins that with stub schedules. Rev 3.5 checks
departure only when the plug-in is below 0.90. The reverse order would not matter in practice,
because a plug-in of 0.90 or more needs an SE ratio in [0.978, 1.022], which no 99% interval at
400 or more draws can exclude 1 from.

Both the bias guard (`abs(mean - truth) < 5 spread`) and the noise-power test read
`calibration_stop(...)[0]`, so neither reads past the stop. `LTMLE`'s noise spread is 1.082 at 800
draws, against 1.110 over all 1,600.

The block readings (`out_blocks.txt`) match the frozen stops:

- density G: 0.000, 0.639, 0.985
- density C: 0.013, 0.798, 0.989
- density T: 0.005, 0.994
- DR T: 0.809, 0.969
- classifier G: 0.878, 0.921
- `LTMLE`: 0.162, 0.987 (then 0.996, 0.972 unread)

There are no departures anywhere. The old reader (all pooled rows) would also have put every arm at
target, so the change to block reading moved nothing. It was committed (`c258b9be`) before set D's
rows existed, and set D's brief was pinned to it.

Observation: DR G reads bias z +2.16 at 400 draws. That is inside the guard, and one |z| > 2 among
nine arms has probability about 0.34. It is not a finding.

**(2) The fresh-seed checks are enough, and the C tail clause needs no different treatment.** For
the grid fix, the 3,000 fresh draws give the same count as the in-sample re-read: 1 exceedance.
The Jeffreys clause is 0.985 at 1 of 3,000 and 0.988 pooled at 2 of 6,000, so the in-sample
reading is not optimistic.

For rule (a), the second classifier G block (draws 400 to 800) was drawn after the fix and never
used to diagnose it. On its own it reads SE ratio 1.015, coverage 0.9475 and plug-in 0.958, against
0.878 on the in-sample block.

In-sample re-reading only affects sizing, and both arms run at R = 3,200 whatever the reading. The
gate itself reads fresh `property_sample` streams. The declaration should give the in-sample count
and the fresh count side by side, as rev 3.6 does. It should also say that the C 20,000 row stays a
defect suspect under the red route, since the factor-3 stop was set after the pilot draws were seen
(impl-review-3).

**(3) The frozen readings follow from the committed pilot with nothing tuned, apart from B1.**

- `collect()` over the three checkpoint directories reproduces `pilot.csv.gz` exactly (93,800 rows).
- `load()` drops the 9,700 superseded rows, and no (label, replicate, reading) appears twice.
- The extension rule, floors (0.90, 0.85, 0.90), margins and ceilings are unchanged. The
  properties module, the canonical study, the law module and regenerate.py are byte-identical to
  `e3c42ffa`.
- The design test's changes since then are the block reader, the frozen-readings recompute, the
  supersede tests and review 2's fixes.
- `FROZEN_PILOT` is a recompute test rather than a typed-in pass. Sizes: every arm is at target,
  so R = 3,200 everywhere, and no part splits.

**(4) The merge changed no declared cell's estimate, SE or ratio error. It did change the coverage
leg (B1).** I refitted one draw per route on the merged tree and compared it with the committed rows
(`out_spot.txt`). The largest relative difference is 1.3e-13 or less in every case:

- density calibration C r1100
- DR T r700
- classifier calibration G r650, from set D
- classifier ratio with steps T r6
- `ic_gap` tail C r2122 (the draw the fix created) and r968
- cluster C r17
- boosting T r6 (a breach draw)
- learned B r3 (eight readings)
- logistic S r4
- `LTMLE` r600
- `SDR` r300

The censored-panel bound, `dose_occupied` and the planning route therefore leave the study's fits
alone.

**(5) The run is ready to declare once B1 is fixed and these items are done:**

- `RUNNER_PARTS` is P1 to P11, and the control streams sit only in P4 (`control_density_G`,
  `control_classifier_G`) and P7 (`control_LTMLE`).
- The pilot rebudget passes: the largest part is 51.9 of 55 CPU-h.
- The seed test passes.
- `collect()` refuses mixed or duplicate sets, and `load()` honours the supersede marker.
- `readings.json` is `reported_readings(pilot, properties)`, and its recompute test skips until
  the run writes it.
- regenerate.py calls `declared_run.run` on the unchanged properties module, so it reads exactly
  the declared gates, with the coverage-leg caveat of B1.

The declaration commit C2 must also update text that is still stale at `ec11f81f`:

- regenerate.py and the `RUNNER_PARTS` comment still say "at the smoke's per-fit times" and give
  0.954.
- Add the block-by-block reading ("draws beyond the stop are ignored, so blocks run ahead change
  nothing").
- Add the interval the coverage leg reads (B1).

The assembly run cannot tell which code wrote a part's checkpoints. Pin every part's brief to the
declaration SHA, and have the assembly brief check each runner's reported SHA before it copies the
checkpoints.

**(6) The regeneration list is not yet complete for the merged code.** Three additions:

1. **The asymmetric-interval screen (new on main).**
   `test_the_screen_lists_every_registered_study_once` requires a row in
   `tests/canonical/asymmetric-audit-screen.csv` for each registered study. So registering
   `mtp-density-tails` needs its screen row in the same commit. Each Fix-9 regeneration (vector-mtp,
   mtp-boundaries, mtp-pricing, mtp-tuning, mtp-policy-variance, dose-response, policy-point-mtp,
   longitudinal-mtp, longitudinal-sdr, shift-policies, stratified-incremental-msm, hazard-mtp)
   replaces rows that its `asymmetric-refit/` records replay. Each therefore needs a `CURRENT`
   entry ("regenerated under the shipped intervals, Fix-9") and a refreshed screen, or the
   refit-record test and the screen tests fail.
2. **`mtp-pricing-censored` is now on the branch** (main's X77). Its one-draw check against the
   committed estimates at 1e-12 can run now, and it should, since the merge also changed
   `_bound_reaches_a_factor` on censored panels. Its cells use `OracleRatio` and the screened
   `QuadraticLogistic`, both with `policy_steps = "omit"`.
3. **`hazard-mtp`.** Main's `0e9ed980` deleted `DoseOnlyRatio` and refuses a wrong mechanism off
   `levels`. The committed `properties.csv` has no mechanism-wrong classifier cell. Rev 3.6's S1
   paragraph ("every committed mechanism-wrong classifier cell ... ran with ratio exactly 1") is
   therefore wrong and should be replaced by "main removed the unused learner". Line 74 of the page
   is already correct on main. Only the line-66 edit stays held: `RatioLogistic` gets the step
   column under rule (a). hazard-mtp stays on the list for PR 1's density cells and rule (a)'s
   classifier cells.

`mtp-tuning` is on the list. None of main's new studies fits a continuous-dose density or
classifier ratio: hazard-time-varying's `up` is on discrete levels, and support_cases' new MTP cases
are mtp-pricing-censored's.

**(7) Nothing was eased.** No margin, floor, threshold, law, cell, count or ceiling changed. The
booster `holds: false` on T and U is the reported tail reading. Those breaches route as learner
limitations under the frozen ceilings (T 3 of 6, U 2 of 4), with no reopen.

## Non-blocking

- N1. Correct the S1 paragraph of rev 3.6, and record main's removal of `DoseOnlyRatio`, as in (6) 3.
- N2. Add the asymmetric-screen bookkeeping and the `mtp-pricing-censored` check to 5.3 and to the
  queue, as in (6) 1 and 2.
- N3. Pin the part briefs and the assembly run to the declaration SHA, as in (5).
- N4. Use C2 to update the stale regenerate.py and `RUNNER_PARTS` text, as in (5).
- N5. Have the declaration say C's ic_gap 20,000 tail rests on an in-sample count and give the
  fresh count beside it, as in (2).

## Verification at 59cad145 (B1 and N1 to N5)

I checked cleverly-tmle `59cad145`, one commit on top of `ec11f81f`, in a `git archive` copy, along
with plan.md rev 3.6's addendum, `c2-declaration-text.md` and `probes/b1-shipped/`. The design test
gives 55 passed and 1 skipped (`readings.json`).

**Verdict: go for declaring.** C2 must carry the text in `c2-declaration-text.md`. One wording fix
is below, and it changes no decision.

**(a) B1 is resolved correctly.**

- The gate reads `fitted.ci`. The docstrings of regenerate.py and the properties module now say so,
  and name the symmetric exceptions: the controls and the pre-fix row.
- `pilot-limits.csv.gz` holds 4,400 density and DR refits. Their estimate and SE match the committed
  rows to 1e-12, and a fast test refits one draw per label. My own probe's coverages match the
  stored limits: C goes from 0.9592 to 0.9633, and DR G from 0.9425 to 0.9450.
- For the slow arms, `calibration_stop` reads the plug-in and the departure test at every count the
  bound allows, at every block up to the stop. It refuses when those counts disagree on a decision,
  and a test covers that refusal. Every stop is unchanged, and the whole study is 0.9261.

One wording fix, not blocking. The plan justifies `NEAR_LIMIT = 0.01` by "probed half-widths within
0.6%", but that rests on 7 draws. The density refits on the same laws widen a side by up to 3.3%
(G) and 1.05% (T), so 1% in both directions is not a demonstrated bound. The conclusion still holds,
for two reasons:

- The skew-widened t never narrows a side, by construction (`delta.py:420`), and the minimum ratio
  over the 4,400 stored refits is 1.0004. So the classifier arms can only gain coverage. Counting
  gains only, their decisions hold up to a 6% widening: worst plug-in 0.920 on G and 0.916 on T.
- MOVER on `LTMLE` can narrow a side, by about 0.6% where I probed it. It holds two-sided at 3%:
  stop 800, plug-in 0.987. `SDR` holds at 3% as well.

Restate the bound as one-sided for the skew-t arms, citing the same-law refits, and two-sided only
for MOVER. No reading changes.

**(b) The whole-study change is a stricter reading the declared rules permit.** Rev 3.5 already
defines an arm's pass as the SE-ratio clause times the coverage clause. The flat 0.9975 was that
product with the coverage clause taken as 1 near 0.95. Entering each target arm's coverage clause
at its shipped pilot coverage, using the worst bounded count, can only lower the figure, from 0.934
to 0.926. It moves no stop, size, threshold or floor. It came from B1, and it was not chosen to make
something pass. It is not tuning.

**(c) N1 to N5 are done.**

- **N1:** the S1 paragraph is rewritten (main's `0e9ed980`, no committed mechanism-wrong cell).
- **N2:** 5.3 has the screen bookkeeping and `mtp-density-tails`' screen row at registration. The
  `mtp-pricing-censored` check has run. Estimate, SE and initial estimate are exact, and only main's
  interval moves the limits, by up to 0.9%. Main's screen already records that move (`neutral`).
- **N3:** every part brief and the assembly brief pin the declaration SHA, and the assembly brief
  checks it before copying any checkpoint.
- **N4:** the C2 text replaces "smoke's per-fit times" and 0.954. It adds the block reading, the
  interval paragraph and 0.926.
- **N5:** the C2 text gives the C tail's in-sample and fresh counts side by side, and keeps the red
  route's defect suspect.

Probes for this check are in the scratchpad. The numbers are quoted above.
