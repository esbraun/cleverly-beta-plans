# mediation-incremental (X5 PR 2): pre-run design review, ipsi 1

**Verdict: fix first.** There is 1 blocker, 2 majors, 5 minors and 6 nits.

- **The blocker is a code one-liner.** The main study has no `PRIMARY_N`, so the declared run
  cannot start.
- **M1 is mostly declaration text, plus a decision for Eric before the run.** The S `de`/`ie`
  calibration rows have a coin-flip chance of reading defect suspect. The declaration says the
  opposite.
- **M2 is a small record change.** As declared, the slow-g study's primary phase fails almost
  surely.
- **No fix needs a new pilot.** No fix moves a threshold, an R, a seed, a cell kind or a stream.

Scope: cleverly-tmle `claude/project-thread-6opwy9` at b3f36870 (the tree is clean, and stayed
clean after the probes), diff 83499957..b3f36870. I checked it against plan 5.1, 5.4 and 5.6, the
last three entries of progress.md, `pilots/ipsi-1/classify-2.txt` and `qscale.txt`, and the
static study as declared and run (`mediation_static.py`, `mediation_static_properties.py`).

Probes (scratch, not committed), about 0.3 CPU-h in all:

- Targeted tests passed:
  - the 13 new declaration tests at the end of `tests/unit/test_mediation_incremental_design.py`;
  - `tests/unit/test_study_provenance.py -k incremental` (5 passed).
- An end-to-end property smoke of both studies on a throwaway record (budget 3 draws a group,
  through `generate_property_rows` and `summarize_properties`). Every family and role is
  written and summarised, and the smoke's targeting displacement is 0.319.
- A `--primary-only` smoke of both studies through `tests.canonical.regenerate.main`. For the
  main study I patched `PRIMARY_N` in memory (B1).
- A null-law type-I pilot: 1,000 draws each of `null_iie` and `null_ide`, truth cell, engine
  settings (m1).
- Pass probabilities computed from the committed pilot CSVs with the study's own sizing
  functions.

## Findings

### B1 (blocker): `mediation_incremental` has no `PRIMARY_N`, so the declared run cannot start

**Evidence**

- `tests/canonical/regenerate.py:996` reads `study.PRIMARY_N` in `_arguments`, which every
  declared and smoke run calls.
- `tests/studies/mediation_incremental.py` defines `N = law.N` (:61) and `PRIMARY_REPLICATES`
  (:351), but no `PRIMARY_N`. `hasattr(mediation_incremental, "PRIMARY_N")` is `False`.
- The slow-g module has it (`mediation_incremental_slow_g.py:62`).
- This is the same defect as static-6 B2.
- With `PRIMARY_N = N` patched in, the primary-only smoke runs, writes `summary.csv`,
  `performance-tests.csv` and `equivalence.csv`, and leaves the tree clean.

**Fix**

- Add `PRIMARY_N = N` next to `PRIMARY_REPLICATES`.
- Add a design test that asserts every attribute the driver reads (`PRIMARY_N`,
  `PRIMARY_REPLICATES`, `draw_and_fit`, `CONFIGURATION`) on both study modules. A dry
  `_arguments(study, here, REFERENCE)` call, as static-6's remediation did, also works.

### M1 (major): about half the time, an S calibration row will read defect suspect; the declaration says otherwise and plans no exit

**Evidence: the rows' stage-2 readings**

S stage-2 readings, 16,000 pooled draws (`mediation_incremental_pilot_calibration_extended.csv`):

| row | SE ratio | c |
| --- | --- | --- |
| `de[0.5]` | 0.974 | 0.58 |
| `ie[0.5]` | 0.960 | 0.58 |
| `de[2]` | 0.964 | 0.55 |
| `ie[2]` | 0.953 | 0.59 |

**What the run does with them**

- At R = 8,000 a row passes the band rule only when the lower end of its 99% interval clears
  0.93. That needs a true ratio above about 0.952: `ie[2]` sits on that point.
- A failure below the band is always a defect suspect (plan 5.1): the interval cannot contain 1,
  and the conservative reading needs an interval wholly above 1.
- So the chance that no S row reads defect suspect is low. All figures use the run's SE-ratio SD,
  √(max(0.572, c) / R):

| basis for the true ratios | `de[0.5]` | `ie[0.5]` | `de[2]` | `ie[2]` | all four |
| --- | --- | --- | --- | --- | --- |
| stage-2 readings | 0.996 | 0.813 | 0.921 | 0.526 | **0.39** |
| predictive over the stage-2 bootstrap SD | 0.985 | 0.766 | 0.878 | 0.521 | **0.35** |
| the 12,000 follow-up draws alone (≈0.982, 0.968, 0.968, 0.958) | ≈1 | 0.97 | 0.97 | 0.76 | **≈0.71** |
| halfway to 1 | 1.000 | 0.999 | 1.000 | 0.998 | 0.997 |

**Consequences**

- The record is `publication_policy="gated"`. A red gated calibration row is a failed scientific
  verdict, so the run copies the record and raises (`declared_run.publish_run`), and the study
  does not publish.
- The declaration's diagnosis already finds no defect (`_SE_FINITE`). But plan 5.1 gives an
  anticonservative row no finite-sample-red route, and 5.6 allows only a code fix or a fresh
  declaration. So a no-defect red would leave the study stuck at a fresh declaration.
- The coverage leg is not the problem. S coverage is 0.940 to 0.944, the coverage-leg family pass
  is 0.99999, and the primary's coverage passes, as below.

**The diagnosis note misstates the reading.** `_SE_FINITE`
(`mediation_incremental.py:184-191`, in `DIAGNOSED` and repeated in the progress log) says: "The
run reads the rows by 5.1's conservative reading; none lies in the defect-suspect region."

- The conservative reading applies only to SE ratios above 1. These rows sit below 1.
- `ie[2]` (0.9526) lies on the region's boundary: 0.9521 at its c, 0.9518 at c = 0.572
  (`classify-2.txt`, `region`).
- What is true is that no row *refuses*: no row's family-wise interval (±3.506 SD) lies wholly
  in the region.
- The R rule did its job. It sizes the SE leg at an SE ratio of exactly 1, as plan 5.4 fixes:
  the SE family pass is 1.0000 and the joint pass 0.99999 at 8,000. But it is blind to rows that
  were screened at 0.953 to 0.974.
- No R inside the budget fixes this. `ie[2]` at 0.9526 needs R ≈ 27,600 for a 0.99 row pass,
  and the rules forbid changing R after the pilot anyway.

**Fix**

1. Rewrite the end of `_SE_FINITE`. For example: "The rows lie inside the band and none refuses
   (no row's family-wise interval lies wholly in the run's defect-suspect region). The run reads
   each by the band rule. An SE-ratio failure below the band is a defect suspect under 5.1, and
   no conservative or finite-sample route applies below 1."
2. Record the prediction in the module docstring and the declaration commit message: P(no S
   calibration row reads defect suspect) is about 0.35 to 0.71, and about 1.00 halfway to
   nominal. Record what a red means: the gated study does not publish, and by 5.6 a no-defect
   red needs a fresh declaration.
3. Put the choice to Eric before the runner brief. The rules allow only one choice: run as
   declared, with the red path stated in advance. Any other choice (for example, S `de`/`ie` as
   documented-limitation readings, as static law S at n = 8000 is) is a relabelling after the
   pilot, which "Never game" forbids without a fresh declaration and a fresh pilot. The run is
   cheap: about 18 CPU-h at the measured rate.

### M2 (major): the slow-g primary phase fails almost surely, contradicting "no row gates on its bias"

**Evidence**

- The primary is the n = 2000, r = 1/3 rung at 400 draws (`mediation_incremental_slow_g.py:61-63`).
- `performance.py:190-199` gates every primary row on three legs at `Margins()`: bias within
  ±0.25 own SD (99% interval), a 99% Clopper-Pearson coverage lower end at or above 0.90, and the
  SE ratio inside (0.80, 1.20).
- At 400 draws the bias half-width is 0.129, so a row passes only when |mean| < 0.121.
- On the rung's pilot (`mediation_incremental_pilot_gslow.csv`, n = 2000, `gt0.529`):

| row | pilot bias (own SD) | P(bias leg passes) |
| --- | --- | --- |
| `te[2]` | +0.19 | 0.08 |
| `te[0.5]` | −0.14 | 0.37 |
| `ie[2]` | +0.13 | 0.44 |
| `de[0.5]` | −0.11 | 0.61 |
| all six | | 0.007 (0.011 predictively) |

- The coverage leg needs 376 of 400 covered. At the pilot coverages (0.930 to 0.951), all six pass
  with 0.018.
- At 2,000 draws the `te[2]` bias leg still passes only 0.52. This is the g+p finite-n bias that
  plan 5.4 says is read, never gated.
- The study's own docstring says "No row gates on its bias or its SE ratio" (:20). Under
  `reporting` the red blocks nothing, but it publishes a red primary verdict on the very
  quantity the plan declares a reading.

**Fix** (one of the following, chosen before the run)

- (a) Preferred: declare the rung's scenario reported:
  `reported_scenarios=frozenset({"S"})` on the slow-g `StudyRecord`. Its primary rows then
  publish bias, coverage and the SE ratio, and pass by declaration
  (`registry.py:213-220`).
- (b) Make the primary the law-S truth cell at n = 2000 and R ≥ 1,200 on the slow-g record.

Either way, state it in the docstring.

### m1 (minor): plan 5.6's null-iie type-I pilot was not run or recorded; my probe reads it clean

**Evidence**

- Plan 5.6: "The null-iie type-I cell for IPSI is read at pilot size first (its IC SD is
  0.00066); a rejection rate above the floor there is diagnosed before declaration."
- No pilot table, `classify` field or `ready()` check covers it.

**My probe:** 1,000 draws each, truth cell, engine settings, no refusals.

| law | effect | rejection | SE ratio | bias (own SD) | own SD over the bound |
| --- | --- | --- | --- | --- | --- |
| null_iie | `ie[0.5]` | 0.049 | 0.954 | +0.03 | 1.46 |
| null_iie | `ie[2]` | 0.051 | 0.984 | −0.01 | 1.09 |
| null_ide | `de[0.5]` | 0.052 | 0.971 | +0.01 | 1.05 |
| null_ide | `de[2]` | 0.056 | 1.006 | +0.01 | 1.00 |

- The type-I rule (99% upper bound below 0.10 at R = 1,000) passes with ≈1.
- Both truths are exactly 0, and the design test asserts it below 1e-12.

**Fix:** record the reading in the declaration before the run. Either quote these figures as the
reviewer's probe or commit a small pilot table. No change to the design.

### m2 (minor): `slow_g_sentence` ignores the declaration's decision not to claim the sentence

**Evidence**

- Plan 5.4 claims the sentence only when every r = 1/3 rung's predictive pass is at least 0.99;
  "otherwise ... the contract makes no slow-g statement".
- `classify_committed()["slow_g_claim"]` is `False`: the n = 500 passes are 0.26 to 0.93.
- `slow_g_sentence` (`mediation_incremental_slow_g.py:159-164`) still returns the sentence
  whenever every gated row passes at the run. On the pilot's predictive passes that happens with
  about 0.05.

**Fix:** declare `SLOW_G_CLAIMED = False`, pinned by a test to `classify_committed()`, and return
`None` unless it is true. Update the docstring (:22-30) to match.

### m3 (minor): `g_targeting_necessity` shows that the untilted arm fails, but nothing measures that the tilt repairs it

**Evidence**

- Decision 1 gates only the untilted `te[0.5]`, as a signed control. That matches plan 5.4
  ("Without the tilt, it must fail on te[0.5]"; the tilted arm is the `g1` reading). The control
  passes with ≈1: the pilot reads +0.705 on S and +0.814 on S0 against a 0.25 margin, with a
  half-width of 0.058 at R = 2,000.
- But a shipped g tilt that did nothing would leave the shipped arm equal to the untilted arm.
  The family would still pass, and only the readings and the exact-law M12 unit test would show
  it.
- The plan's own wording ("which the comparison needs") points to a comparison.
- On the pilot, the paired displacement of `te[0.5]` (untilted minus tilted, in the tilted arm's
  SD) is about 0.88 on S and 0.92 on S0.
- The shared `Necessity` rule cannot be reused, because it requires the positive arm's bias to be
  equivalent, and the tilted `g1` `te[0.5]` reads −0.22 on S.

**Fix:** publish the paired displacement of the two arms' `te[0.5]` as a declared reading, with
the prediction above. A gated displacement needs a new shared rule and can wait.

### m4 (minor): the main module docstring is stale and declares no reading

**Evidence**

- `mediation_incremental.py:1-42` still says "in progress", "what is fixed before the engine
  pilot" and "the families and the record follow in later steps".
- It declares no families, counts, readings or predictions. The static docstring did
  (`mediation_static.py` module docstring: families, red-cell routes, primary and readings).
- A reading cannot change after the run.

**Fix:** rewrite the docstring as the declaration, in one docstring-only commit. Include:

- the families and their R: 8,000; 4,400 / 2,000; 2,000; 1,000;
- the calibration prediction of M1;
- the consistent family's designed pass (n5);
- the controls' predicted readings: every one ≥ 0.56 own SD, P(discriminated) ≈ 1;
- the targeting-necessity displacement prediction: smallest S0 `de[0.5]` ≈ 0.33 against 0.25;
- the type-I reading of m1;
- where the readings' predictions live (`LIMITS`, the pilot CSV);
- the primary prediction: about 0.98. The coverage legs pass with 0.986 at 1,200, and the bias
  and SE-ratio legs with ≈1.

### m5 (minor): the slow-g study reads red rungs against a truth cell it does not run

**Evidence**

- The docstring (:28-30) reads a red n = 500 rung by "the truth cell's own SE ratio at n = 500"
  and a red n = 2000 or 8000 rung "against the truth cell's calibration at that n".
- The study fits no truth cell (`_replication` fits only the rungs). The figures are the pilot's
  (`mediation_incremental_pilot_gslow.csv`, truth rows).
- The prediction is that the n = 500 rung goes red: its six rows pass together with about 0.06.
  So this reading is the likely published one.

**Fix:** either add a diagnostic truth cell per size on the same draws, or reword the docstring
to cite the pilot's truth rows.

- The truth cell costs 2,000 fits at each of n = 500, 2000 and 8000: about 10,500 n = 2000
  equivalents, about 1 CPU-h at the measured rate.
- n = 500 alone is about 500 equivalents.

Also add `X5-slow-g` to the runner brief's handoff list. A red rung needs the owner row and the
`red_cells.CLAIMS` entry in the PR that registers the result (5.6).

### Nits

- **N1.** `_Q_REMAINDER` quotes the n-scaling of `q1 te[2]` and `q2 te[2]`, but it is also the
  note for `q2 te[0.5]` and `q1+h1 te[2]`.
  - Add `q2 te[0.5]`'s own sequence: −0.35 / −0.17 / −0.08 at n = 500, 2000 and 8000.
  - Note that `q1+h1` was not in the n-ladder.
- **N2.** Plan 5.4 names a stream `x5i-controls`, which the declaration rightly does not use: the
  plug-in rides the `b3` draws and M12 rides `x5i-gtilt`. Say so in the `STREAMS` comment, so the
  omission reads as deliberate.
- **N3.** Decision 4 is fine. The plug-in row borrows the targeted fit's SE, as in the static
  study, and no verdict reads its coverage or SE ratio. Say in the docstring that those two
  published columns use a borrowed SE.
- **N4.** The `targeting_necessity` controls are unsigned (the shared `necessity_verdicts`), while
  `CONTROL_LIMITS` gives their signs. Every pilot mean has its limit's sign. Accept it, or add
  the side to the docstring as a reading.
- **N5.** The consistent family passes with 0.9512 at R = 4,400 by the rule (s = 0.003), and with
  0.916 at s = 0.005.
  - The rule re-reads only the three driver rows at their extended means. The other 15 rows of
    those cells keep their engine-pilot values, for example `q1+h1 te[2]` at −0.125 against −0.140
    extended.
  - With every extended mean the pass is 0.982 at 4,400.
  - That is as 5.1 fixes, so do not change it. Record both figures in the declaration.
- **N6.** The `null_iie` `ie[0.5]` spread is 1.46 times its `EFFICIENCY_BOUNDS` entry, because
  the bound is not the spread at a degenerate null. It is used only as the synthetic scale and in
  the power design, so no change is needed.

## Questions checked, with no finding

**Can each control fail as designed at its R?** Yes, with P ≈ 1 everywhere.

- Every must-fail control holds on its declared side at its R:
  - `q1+b1 te[2]` −2.37;
  - `g1+p1 te[2]` +1.75 on S and +1.73 on S0;
  - `h1+b2 de[2]` +5.23 on S and +6.39 on S0;
  - `q1+p1 de[2]` −0.96;
  - M12 `te[0.5]` +0.71 on S and +0.81 on S0, at R = 2,000.
- The plug-in is gated on `de`/`ie` at both δ at R = 4,400 (`b3` is consistent). Its smallest
  value is S0 `de[0.5]` at −0.56. The family's displacement minimum is about 0.33 against 0.25,
  with a paired SE below 0.025.
- `test_every_control_reads_on_the_side_of_its_limit` pins each side to its limit's sign, and
  every pilot mean has that sign.
- The calibration controls fail the band by construction:
  - shrunken SE: 0.70 × (0.95 to 1.0) ≈ 0.67 to 0.71;
  - noise: about 1/√(1 + (own/eff)²) ≈ 0.69 to 0.71.

**Do the second arms reuse the fit's own folds and fits?** Yes.

- `law.retarget` takes the result's own nuisances and its bound, and refits the deterministic
  out-of-fold pseudo-regressions from them.
- `test_the_second_arms_are_the_engine_s_on_the_same_fits` checks both arms against
  `law.initial(...).target(...)` to 1e-12, checks the shipped effects equal the result's, and
  holds a nonzero-difference witness.

**Are seeds and streams distinct?** Yes.

- Record seeds 20261341/42 (main) and 20261343/44 (slow-g) are fresh, as the test asserts.
- Every property draw is `stream_seed` over a `\x1f`-joined label (stream, law, cell, replicate)
  with resampling-seed entropy. The pilots' labels carry `/ipsi-1` and the run's do not.
- Primary draws use `replicate_seed` on the record seed, and primary fits use their own `-fit`
  streams.
- `g1` runs on `x5i-robustness` (the reading) and `x5i-gtilt` (the necessity pair): disjoint.

**Can a refused draw bias a verdict?** No gated verdict can.

- A refusal is not redrawn, and every gated leg is read by `failures.py` at any split of the
  surviving range.
- Calibration readings take the least-favourable split, and noise controls are indexed by
  replicate.
- A cell's key carries its second arm. The plug-in cannot refuse, and the M12 arm refused 0 of
  2,000 in the pilot.
- The only unsolved cap refusals are in reading cells (`S g1+b1`) and the slow-g n = 500 rung,
  where 2 in 1,000 is far inside the 20-draw allowance.
- Slow-g loses a whole size's draw when any rung refuses, the r = 1/5 readings included. That
  costs the gated r = 1/3 rows at most a few draws, inside the failure leg.

**Do the classify and ready gates match 5.1 and 5.4?** Yes.

- They cover: no calibration R; owed calibration or follow-up pilots; a refusing departure; any
  cell over 0.005 (truth cells, second arms and every pilot included); owed or incomplete
  extended pilots; the slow-g pilot; unreplayed cap refusals; crashes; and `DIAGNOSED`
  completeness, non-emptiness and staleness.
- They also cover the 5.4 records: the coverage-leg family pass and the region at R.
- The calibration screen uses z = 3.506 over 22 rows, and each row's c in its refusal test.
- The only gap is 5.6's type-I pilot (m1).
- `classify-2.txt` reproduces from the committed tables (`test_the_declared_counts_are_the_
  committed_pilots`).

**Is anything from the 5.4 family list missing?** No.

- `interval_calibration` has 22 rows plus the shrunken-SE and noise controls (66 cells).
- The other families are all there: `mediation_robustness` (27 consistent cells, 6 must-fail, 12
  reading), `g_targeting_necessity`, `targeting_necessity` (plug-in on the `b3` draws),
  `type_i_error`, `power`, and the slow-g ladder as its own reporting study.

**Is the type-I and power sizing right?** Yes.

- Type-I reads 0.05 on the probe (m1).
- Power at the truth cell's real spread (S `ie[2]`: own/eff 1.07, SE ≈ eff) is about 0.89 against
  the design's 0.912. Its rule (99% lower bound above 0.80 at R = 1,000) passes with ≈1. The S0
  rows have power ≈ 1.

**Is every author decision sound?**

- Decision 1: per plan; see m3.
- Decision 2: passes with about 0.98, as in static.
- Decision 3: the rung roles are per plan (5.4); see M2 for the primary.
- Decision 4: per the static precedent; see N3.
- Decision 5: right. IPSI declares no reading families: no n = 8000 or root-n rows in 5.4.

## Verdict

**Fix first.** The fixes need no pilot re-run, no smoke beyond a `--primary-only` check of the
main study, and no new design review if they stay as listed:

- B1: add `PRIMARY_N`, with its test;
- M2: the slow-g record's `reported_scenarios`, or another primary;
- M1, m1, m2, m4, m5 and the nits: declaration text and one small guard;
- m3: one reading.

The M1 decision (run as declared, with the red path stated) goes to Eric before the runner brief.
