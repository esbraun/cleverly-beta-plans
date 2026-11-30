# X130 plan review 13 (rev 15)

**Verdict: amend then implement.** This review has no blockers and 5 majors. None of them asks for
a rule to be loosened. Rev 15 keeps the strict P-mis floor and says honestly what it implies. But
the consequence it fixes in advance for a red P-mis cell cites a rule that does not say that. It
also skips the repository's red-cell procedure and contradicts the plan's own merge condition. The
new scope sentence draws a distinction that the report it ships beside does not draw. The P-slow
redesign is the right direction, but a measurement of the corrected code shows two problems. The
SE-ratio condition is unlikely to be met in the form the plan states. And the drift flag on P-slow
is driven by the spread of each data set's `Delta`, not by its mean, so tuning on mean `|Delta|`
with a sign check measures something other than what the plan describes.

I read rev 15 on plans `origin/main` (`68044d13`; rev 15 is `f7b0abbf`, diffed against rev 14
`37563b04`). In cleverly-tmle I read branch `claude/project-thread-2q1eja` at `4ebaafa7`, with the
uncommitted study code (`tests/studies/_learner_assessment_{laws,cells,rules}.py`). The laws file
is byte-identical to the project-files copy `x130/study-code/`. I read the pilot data in
`/mnt/project-files/x130/study-pilot/` (`pilot-summary.md`, `pilot.jsonl` and `pmis-extra.jsonl`).
Reviewer: Opus plan review, 2026-11-30.

Counts: **0 blockers, 5 majors, 6 minors, 3 nits.**

Scratch scripts (both run from the cleverly-tmle root with `.venv/bin/python`):

- `/tmp/claude-0/-home-user/91f844e2-714d-5482-bec5-e29e143ef09e/scratchpad/r13/pslow.py`: the
  direct simulation of the corrected P-slow, L1, seeds from 10,000, 400 draws per `b` and `n`.
- `/tmp/claude-0/-home-user/91f844e2-714d-5482-bec5-e29e143ef09e/scratchpad/r13/drift.py`: the
  shipped drift tool (`cells.drift_sample`) on L1 at `n = 1000`. It ran 40 data sets of P-slow at
  `b = 0.3` and 16 of P-ok, seeds from 20,000.

## Review 12 findings: status

| finding | rev 15 / `4ebaafa7` | status |
| --- | --- | --- |
| M1 floor 30 of 30, red cell likely, consequence fixed in advance | floor stated, prediction recorded as a prediction, rule kept, claim-level rule left to Eric and required not to come from the pilot | resolved in substance. The fixed consequence is unsound as worded (M1 below) |
| M2 scope sentence, "may understate", confident-fail shares | 2.1, section 1, section 3 row, `SCOPE_SENTENCE` and `validation-methods.md` changed; cell 1 prints the shares | resolved in the sentences. The report's per-reading sentence still says "lies outside" for a reading that is only not shown inside (M2 below) |
| M3 P-slow configuration, sign, lever | the note is corrected, the code is corrected (`SLOW_EXPONENT = 0.3`, `PROPENSITY_EXPONENT = 0.5`, no floor), and tuning reads mean `\|Delta\|` | the configuration and the sign argument are resolved. The tuning target and the SE condition are not sound yet (M3, M4, m1, m2) |
| m1 the 7 samples | `pmis-extra.jsonl` added; "every one" kept | partly resolved. The rows carry point readings only (m4) |
| m2 printed reading | each pipeline's failing reading in its own units, a t-interval, no ratio; P-ins noted | partly resolved. The SD-mismatch point is dropped (m3) |
| m3 docs quote the study; mechanism a hypothesis | methods-learners text changed | resolved in the plan. `4ebaafa7` puts the pilot's numbers into `validation-methods.md` (m5) |
| N1 `refutation.md` conditional | changed | resolved |
| N2 P-slow band, cell 3 fallback | band named; on failure "cell 3 is then not run" | over-remediated: the fallback now drops P-ok's ceiling as well (M5). The condition is not in "True status" (N2) |
| N3 commit rev 14 | committed and merged | resolved |

## Checks that hold

- The floor arithmetic: at `p >= 0.999` the 5% point of Binomial(30, `p`) is 30, and from 0.99
  to 0.998 it is 29. That matches review 12's `floor.py`.
- The 7-sample figures reproduce from `pilot.jsonl` (seed 101) and `pmis-extra.jsonl` (201 to
  206). Smooth: -0.044 to 0.564, mean 0.236. Rough: 0.126 to 1.322, mean 0.584. The correlation
  between generators is 0.80.
- Review 12's prediction (rule pass 0.4 to 0.75 per cell) survives a refit to the 7 rows. A
  bivariate normal at the observed means, SDs and correlation 0.8, with an SE-ratio and coverage
  pass rate of 0.6 to 0.9, gives a per-sample both-generator pass of 0.02 to 0.03. That gives
  P(30 of 30) of 0.40 to 0.55. Without the 1.322 outlier it is 0.87 to 0.91. The 0.4 to 0.75 is a
  fair stated range.
- The new P-slow `k` values: `round(1000^0.5) = 32`, `round(4000^0.5) = 63`,
  `round(1000^0.3) = 8` and `round(4000^0.3) = 12`. `slow_k` and `propensity_k` have no floor, as
  stated.
- The pilot numbers: P-slow SE 0.297 against P-ok 0.094 (`pilot.jsonl` direct rows), and
  `Delta(1/2)` -0.139 (half-width 0.063). The SE-ratio convention is `mean(SE) / sd`
  (`laws.status`), so the 3.3 to 3.6 is an inflated SE, which is consistent with the note.
- Section 1 now says "may understate". The `refutation.md` line is conditional.

## Findings

### M1 (major). The consequence fixed in advance for a red P-mis cell cites the wrong rule, skips the red-cell procedure, and contradicts the plan's own merge condition

Location: section 5, cell 1, "What a red P-mis cell means is fixed now ... under the
theory-and-comparators rule the red cell blocks only the claim it reads, so Part A's tools still
ship."

- Theory and comparators
  (`docs/architecture-invariants.md:33-51`) governs a missing comparator and missing theory. It
  says nothing about a red validation cell. Review 12 M1(3) introduced this attribution, and rev
  15 copied it. Neither one is right.
- The rule that does govern this case is `docs/development/method-benchmarking.md`, "Red cells"
  (`:601-614`). Diagnose every red cell first. A genuine defect (in the algorithm, or a design
  that measures the wrong thing) is fixed and rerun under a fresh declaration. With no defect, the
  cell is published red under `reporting` with an owner row, and the route is declared before any
  repeat run. Rev 15 jumps straight to the second route. Whether the understatement is a defect is
  an open question that the plan should not settle now. One reading is that the generators are too
  smooth to carry L1's interactions, which could be a tool design to fix. The other is that it is
  an inherent property of learned laws, which would be a limit to publish.
- Section 1, "What ships" (`plan.md:75-76`): "Each part merges only after its Python studies pass
  and are committed (project rule)". "Part A's tools still ship" with a red cell contradicts that
  sentence unless the red-cell route is named as the exception. A ship decision is also not the
  remediation's to make in advance. Rev 15 rightly sends the claim-level rule to Eric, and the
  merge with a published red cell belongs beside it.

Keeping the strict floor is right. The pre-registered printouts (agreement rate with its interval,
confident-fail shares, the understatement) are honest and should stay. Fix the wording:

1. Replace the theory-and-comparators sentence with the red-cell procedure. A red P-mis cell is
   diagnosed. If no defect is found, it is published red under `reporting` with an owner row, and
   the docs and section 1 state the measured rate. If the diagnosis finds a design defect, the fix
   and its rerun go under a fresh declaration. Then the fix must be one that the method-benchmarking
   list of gaming does not cover. For example, a richer generator chosen for realism reasons is
   allowed. A generator chosen because P-mis then fails is not.
2. Amend "What ships" to name that route as the only way Part A merges with a red cell. Put
   "merge Part A with a published red P-mis cell" to Eric together with the claim-level question.
   Do not pre-decide it.

### M2 (major). The report still says "lies outside its equivalence band" for a reading that is only not shown inside, which now contradicts the scope sentence beside it

Location: `src/cleverly/validation/refute.py:4243-4254` (`_band_sentence`);
`_learned_plasmode.py:395` and its detail line (`:399-407`, `'inside' if item.inside else
'outside'`); plan 2.1 and section 3.

`BandReading.inside` is true when the interval is wholly inside the band. When it is false, the
per-reading sentence swaps "lies inside" for "lies outside". The result is "On the learned law of
the generator named here, the standardized bias ... lies outside its equivalence band". The detail
line prints `outside [-0.2, 0.2]` in the same way. The pilot's P-ok smooth bias, 0.099
[-0.003, 0.202], reads "lies outside" although its point estimate is halfway inside the band. The
new `SCOPE_SENTENCE`, printed in the same report, says that a reading "wholly outside its band
shows a problem", while one "not shown inside its band is common even for a valid pipeline". The
user is told a reading "lies outside" and is not told which of the two kinds it is. Review 12 M2's
point was that the user must be able to tell them apart, and `4ebaafa7` changed only the summary
sentence.

Fix: give the learned plasmode's per-reading sentence and detail label three states: inside, not
shown inside (the interval crosses an edge) and wholly outside. Name the change in section 3 (the
`_band_sentence` row or a new one). Pin it in `test_learner_assessment.py` with a crossing-interval
witness and a wholly-outside witness. Because `_band_sentence` is shared with `generated_outcome`
and `plasmode`, either change it for all of them (and check their docs) or give the learned
plasmode its own wording. Say which in the plan.

### M3 (major). P-slow's SE-ratio condition, as worded, is unlikely to be met at `n = 4000` and is borderline at `n = 1000`, and the tuning lever pushes it the wrong way

Location: section 5, pipelines, "P-slow's SE must be usable: its direct-simulation SE ratio lies
in `EquivalenceBands().se_ratio` (0.85 to 1.15)".

Direct simulation of the corrected code (`pslow.py`, 400 draws each, SE ratio `mean(SE)/sd`; at
400 draws the ratio's own SE is about 0.035):

| `b` | `k` at 1000 / 4000 | SE ratio, `n = 1000` | SE ratio, `n = 4000` | coverage 1000 / 4000 | bias, effect scale, 1000 / 4000 |
| --- | --- | --- | --- | --- | --- |
| 0.2 | 4 / 5 | 0.82 | 0.77 | 0.83 / 0.75 | 0.064 / 0.039 |
| 0.3 | 8 / 12 | 0.83 | 0.79 | 0.83 / 0.74 | 0.061 / 0.042 |
| 0.4 | 16 / 28 | 0.88 | 0.81 | 0.87 / 0.79 | 0.056 / 0.038 |
| 0.5 | 32 / 63 | 0.90 | 0.83 | 0.88 / 0.85 | 0.051 / 0.029 |

The propensity fix worked: the SE is no longer inflated (3.3 to 3.6 before). Now the ratio is
*below* the band. At `n = 4000` every `b` from 0.2 to 0.5 is below 0.85. At `n = 1000` only
`b >= 0.4` reaches the band, and only by its point estimate. Slowing the outcome (smaller `b`),
which is the plan's lever for the flag, lowers the ratio further. A short SE is the expected
companion of a remainder that is not negligible, because the influence-curve SE does not carry the
remainder's own variation. So the flag target and the band condition pull against each other
through the one lever the plan declares.

The plan also does not say:

- at which `n` the condition applies (cell 3 runs at `n = 1000`, and true status reads both);
- whether the point ratio or its 95% interval must lie inside the band (P-ok's entry uses the
  interval);
- whether the propensity exponent is a declared lever (it sets the weights, so it sets the ratio).

This review does not recommend widening the band to let P-slow in. The plan must settle the
three points above before tuning starts, as part of the design, and must not settle them from these
numbers. It should also record the likely outcome. As worded, the condition will probably fail,
and then cell 3's fallback applies (M5). If the owner judges that the condition's purpose (rev
14's "usable" SE, which was about inflation) is better served by a different condition, that is a
design change for Eric. It needs a reason that comes from the control's purpose, recorded before
tuning.

### M4 (major). On the corrected P-slow, the drift flag responds to the spread of each data set's `Delta`, not to its mean, so "mean `|Delta(1/2)|` with the sign checked" does not tune the property the plan describes

Location: section 5, pipelines, "Tuning moves `b` ... and reads the tuning set's mean
`|Delta(1/2)|`, with the sign checked against the change in P-slow's direct-simulation bias"; cell
3.

The shipped drift tool on 40 data sets of P-slow at `b = 0.3`, `n = 1000` (`drift.py`) flagged 24
of 40 (0.60). Each data set's `Delta(1/2)` had mean +0.088 SE (SE of the mean 0.065), SD 0.41
and mean absolute value 0.34, and 16 of 40 (0.40) were negative. Flags fell on both signs. Most
half-widths were 0.09 to 0.18, because the tool stops at 40 draws (`DRIFT_MAX_DRAWS`), not at the
pilot's 0.063. P-ok on 16 data sets flagged 2 (0.125), with SD 0.15 and mean absolute value 0.12.

So:

- The mean `|Delta|` is about four times the mean `Delta` and is driven by data-set-to-data-set
  spread. Tuning it to "the flag target" moves the spread, not the population drift that P-slow's
  true status (a bias that shrinks with `n`) describes. "The sign checked" has no referent for a
  mean of absolute values.
- The flag count on P-slow counts flags of either sign as correct positives. A data set whose
  `Delta` has the opposite sign to the population trend is flagged "right" for a different reason.
  That is a property of the tool (it reads this data set's remainder), not a defect. But cell 3's
  status column ("vanishing remainder", from the direct simulation) and the docs must say which
  quantity the flag reads.
- The starting point "a mean `Delta(1/2)` of 0.2 SE" is a signed population figure. At `b = 0.3`
  the mean is 0.09 while 60% are already flagged.

Fix: tune on the flag count itself, which is the quantity the rule reads (174 of 200). Print three
things beside it: the mean signed `Delta(1/2)` with its interval, the mean `|Delta|`, and the
between-data-set SD. Make the sign check a check on the mean signed `Delta` over the tuning set
(its 95% interval must exclude 0, or at least not sit on the wrong side), against the
effect-scale bias change (m1). In 2.3 or cell 3, state that a single data set's flag reads that
data set's drift, whose sign can differ from the population trend. The docs should not describe the
flag as measuring how the bias shrinks with `n`. These are 56 data sets at one `b` and `n`. They
show the effect exists and is large, not its exact size. The tuning set will measure it.

### M5 (major). The N2 fallback drops all of cell 3, including P-ok's false-flag ceiling and the P-mis blind-spot reading, which do not depend on P-slow

Location: section 5, pipelines, "cell 3 is then not run, and the docs state drift's reading
without a measured positive control".

Review 12 N2 proposed that P-slow leave cell 3 while P-ok's ceiling and P-mis's blind-spot reading
still run. Rev 15 goes further, and its remediation table says so. P-ok's ceiling (at most 19 of
200) is the only measured specificity of the drift flag, and `tau` is shipped as
`DRIFT_FLAG_TAU`. It is tuned on P-ok's own tuning set, so it does not need P-slow. With M3
making the fallback likely, this would ship a flag whose false-alarm rate was never tested on the
cell's data sets. Dropping a cell after results is listed as gaming in method-benchmarking. Before
results it is allowed, but it still removes evidence that costs nothing extra to keep.

Fix: if P-slow does not qualify, P-slow leaves cell 3. P-ok's ceiling and the P-mis blind-spot
reading still run and are read. The docs state that the flag's sensitivity has no measured
positive control. Consider also whether the flag should then ship as a reading, not a flag. That
question is Eric's.

### m1 (minor). The units of P-slow's sign check are unstated, and in per-`n` SD units the sign reverses

`Delta` is in units of one fit's SE, so its sign is the sign of the raw remainder change. P-slow's
direct-simulation bias on the effect scale falls from 0.061 to 0.042 (`b = 0.3`). In each `n`'s
own SD it rises from 0.60 to 0.80, because any rate slower than `n^-1/2` grows in SE units. The
plan quotes P-mis in per-`n` SD (1.66 and 2.78), so a reader could easily compare in those units
and get the wrong sign. Review 12's own wording ("in SE units") invited this. State that the
comparison is on the effect scale, or uses one common SE.

### m2 (minor). P-slow's `k` is fixed when the learner is built, so the tool's share refits keep the full-`n` `k`. The study's own `Delta` reading must do the same

`_p_slow` takes `n = len(frame)` and builds `KNeighbors*(k)`. `_TrainingShare` trains that same
object on a share, so at share 1/2 the tool fits `k = 8` on half the rows. A study-code
`Delta(1/2)` "without `_TrainingShare`" that calls `laws.fit` on a half frame would rebuild with
`slow_k(500) = 6`, which is a different learner sequence. State that the study reading builds the
learners at the full `n` and trains them on the share. Also state that "`k` grows with `n`"
describes the direct simulation's two `n`, not the tool's shares.

### m3 (minor). Review 12 m2's second point (different SDs) is dropped, and "in the same units" hides it

P-mis's bias reading is in SDs of the plasmode's draws on the learned law. The true value is in
SDs of the direct simulation on L1. These are different SDs, and part of the understatement can
come from them. Print the effect-scale bias and both SDs, as review 12 asked, or say why not.
The remediation table does not mention this point.

### m4 (minor). `pmis-extra.jsonl` carries point readings only, so "every one of the 7 failed" and any confident-fail statement cannot be checked from the cited file

Its rows have no intervals, licensing, verdict or failure count. In `pilot.jsonl`, seed 101 has
all of these. Review 12 m1 asked for each sample's pass or fail, and any confident failure, per
generator. From the nominal half-width at 400 draws (about 0.10 SD), the rough bias fails
confidently on 6 of 7 (all but seed 101), so the claim is very likely true. But the file should
carry the tool's own intervals and verdict, or the plan should say that the verdicts are inferred.
`pilot-summary.md` still says "most", and rev 15's reconciliation ("most referred to the rough
generator") is not written there.

### m5 (minor). `4ebaafa7` puts the 7-sample pilot's numbers into the technical reference, against rev 15's own "quote the study, not the pilot"

`docs/technical-reference/validation-methods.md:3664-3672` now says that main-terms GLM "read 0.24
SD (smooth generator) and 0.58 SD (rough generator) on average over 7 samples, while still failing
the band rule on each". It names neither L1 nor `n = 1000`. Section 7's `validation-methods.md`
item does not list it. The reassuring clause ("still failing ... on each") is the claim M1 predicts
the study may contradict. Either drop the numbers and keep the mechanism-free sentence, or label
them (L1, `n = 1000`, 7 samples, pre-study) and add to section 7 that cell 1's readings replace
them after the run.

### m6 (minor). The prediction is for L1 at `n = 1000`, but the plan applies it "per law and `n`", and it does not state the joint consequence

The 7 samples are all L1 at `n = 1000`. L2 and `n = 4000` (true bias 2.78 SD) are not measured, so
say "on L1 at `n = 1000`". With 0.4 to 0.75 per cell, all four P-mis cells are green with
probability of roughly 0.03 to 0.3 if the cells were independent. State that a red P-mis result
is the expected outcome. Also note that when the agreement rule itself is red, mutation control
(b) (which must fail that rule) cannot separate the real tool from the mutated one. The printed
confident-fail shares are then what carries the comparison. Say so, so that nobody reads the
control's "fail" as support.

### N1 (nit). `progress.md` still says "cell 1 prints that ratio"

Rev 15 prints no ratio (m2 of review 12). The rev 14 sentence in `progress.md` was kept. Reword it.

### N2 (nit). The SE condition is not in "True status"

Review 12 N2 asked for it there. It sits in the pipelines paragraph. Move it, or add a cross-reference,
together with M3's `n` and point-or-interval choice.

### N3 (nit). "Shows a problem" is strong for one reading among six

A valid pipeline's licensed readings fail confidently at a small but nonzero rate (perfect
generator about 0.0015, P-ok's `q_delta` about 0.04 per sample). "Is strong evidence of a problem"
matches the ideal-rate sentence's "evidence and not proof". This is optional, but if it is
changed, change it in 2.1, `SCOPE_SENTENCE` and both docs together.

## Commands

```
cd /home/user/cleverly-beta-plans
git diff 37563b04 origin/main -- rows/X130/plan.md rows/X130/progress.md

cd /home/user/cleverly-tmle
git show 4ebaafa7
.venv/bin/python <scratchpad>/r13/pslow.py 400 0.2,0.3,0.4,0.5 1000,4000   # M3, m1
.venv/bin/python <scratchpad>/r13/drift.py 40 0.3 P-slow                   # M4
.venv/bin/python <scratchpad>/r13/drift.py 16 0.3 P-ok                     # M4
```

`<scratchpad>` is `/tmp/claude-0/-home-user/91f844e2-714d-5482-bec5-e29e143ef09e/scratchpad`.
These scripts set `laws.SLOW_EXPONENT` per process. They do not change the study files.

## Remediation (rev 16)

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| M1 | adopted | 5, cell 1 | A red P-mis cell follows method-benchmarking's "Red cells" route (diagnose; fix and redeclare a defect; otherwise publish red under `reporting` with an owner row). The theory-and-comparators attribution is removed. Whether Part A merges with a published red cell is put to Eric beside the claim-level question. |
| M2 | adopted | 2.1, 3 | cleverly-tmle `337b2d89`: `_band_place` and `_band_sentence` give three places (inside, not shown inside, outside) in the detail line and licence sentence of `generated_outcome`, `plasmode` and `learned_plasmode`, with witness tests. |
| M3 | adopted, with a decision to Eric | 5, True status | The condition is stated at `n = 1000` on the point ratio, the propensity exponent is fixed (not a lever), and its purpose (no inflated SE) is recorded. Two conditions are put to Eric: ratio at most 1.15 (recommended, from the purpose) or inside 0.85 to 1.15. Tuning follows the recommendation until he answers. The band is not widened. |
| M4 | adopted | 5, pipelines; cell 3 | P-slow tunes on the flag count; the signed mean `Delta(1/2)` with its interval, mean `|Delta|` and between-data-set SD are printed; the sign check is on the signed mean on the effect scale; the plan and docs say a flag reads one data set's drift. |
| M5 | adopted | 5, True status; cell 3 | If P-slow does not qualify it alone leaves cell 3; P-ok's ceiling and P-mis's blind spot still run and are read. Flag versus reading is put to Eric if it happens. |
| m1 | adopted | 5, pipelines | The sign comparison is on the effect scale. |
| m2 | adopted | 5, pipelines | The study's `Delta` reading builds learners at the full `n` and trains on the share, as the tool does. |
| m3 | adopted | 5, cell 1 | The bias is printed in draw SD, on the effect scale, and with both SDs. |
| m4 | adopted | 5, cell 1; project files | The plan says seeds 201 to 206's verdicts are inferred from their readings; `pilot-summary.md` now says all 7 failed, with that note. |
| m5 | adopted | none (code) | `337b2d89` replaces the pilot numbers in `validation-methods.md` with a pointer to the study. |
| m6 | adopted | 5, cell 1 | The prediction is stated for L1 at `n = 1000`, with the four-cell joint estimate and the expected red result; control (b) is not read as support when the agreement rule is red. |
| N1 | adopted | progress.md | Reworded. |
| N2 | adopted | 5, True status | The SE condition moved there. |
| N3 | adopted | 2.1, 7; code `668f8665` | "Strong evidence, not proof, of a problem" in 2.1, section 7, `SCOPE_SENTENCE` and `validation-methods.md`. |
