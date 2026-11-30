# X130 plan review 14 (rev 16)

**Verdict: amend then implement.** No blockers, 2 majors. Rev 16 resolves most of review 13. The
three-place band code is correct and its helper tests pass. The P-slow text now describes what
the flag reads. The fallback keeps P-ok's ceiling. No rule is loosened.

Two things are still wrong:

- The recommendation on the first pending choice (merge Part A with a published red P-mis cell)
  is given with no reason and no condition. It pre-commits to shipping whatever the cell reads,
  and section 1 was not amended as review 13 asked.
- The second pending choice (P-slow's SE condition) is probably moot. A new measurement of the
  shipped drift tool shows the flag count barely moves with the declared lever `b`. It sits near
  0.6 to 0.7 against the 0.87 tuning target, and `tau` still has to rise for P-ok. Under either SE
  condition, P-slow will very likely not qualify. The decision that matters, flag or reading, is
  deferred to "if it happens".

I read rev 16 on plans `origin/main` (`97928e48`), diffed against rev 15 (`f7b0abbf`), and review
13 with its remediation table. In cleverly-tmle I read branch `claude/project-thread-2q1eja` at
`668f8665`: commits `337b2d89` (three places) and `668f8665` (scope wording), and the uncommitted
study code. I also read the pilot files in `/mnt/project-files/x130/study-pilot/`.
Reviewer: Opus plan review, 2026-11-30.

Counts: **0 blockers, 2 majors, 5 minors, 2 nits.**

## Review 13 findings: status

| finding | rev 16 / `668f8665` | status |
| --- | --- | --- |
| M1 red P-mis consequence, wrong rule, merge condition | theory-and-comparators attribution removed; the red-cell route is cited; the merge is put to Eric | partly resolved. Section 1 "What ships" (`plan.md:75-76`) is unchanged, which was review 13's fix 2. The gaming guard in fix 1 is missing. The recommended answer pre-decides the merge (M1, m3 below) |
| M2 three-place report | `_band_place`, `_band_sentence` in `refute.py`; detail lines and sentences of `generated_outcome`, `plasmode`, `learned_plasmode`; section 3 row; witness tests | resolved. The detail-line wiring is not pinned by a test (m4) |
| M3 SE condition | stated at `n = 1000` on the point ratio; propensity exponent fixed; purpose recorded; two options to Eric; band not widened | resolved as a statement. Review 13 also asked the plan to record the likely outcome, and the recorded outcome is incomplete (M2, m2) |
| M4 flag reads spread | tunes on flag count; signed mean, mean `\|Delta\|` and SD printed; per-data-set sentence | mostly resolved. The sign check has no rule or consequence (m1). The sentence is in section 5 only, not in 2.3 or cell 3 (m5) |
| M5 fallback | P-slow alone leaves; P-ok and P-mis run; flag versus reading to Eric if it happens | resolved. The timing of the Eric question is now the issue (M2) |
| m1 effect scale | stated | resolved |
| m2 full-`n` `k` | stated | resolved (wording nit N1) |
| m3 two SDs | bias printed three ways | resolved |
| m4 inferred verdicts | stated in the plan; I checked `pmis-extra.jsonl`: the rough bias readings of 201 to 206 are 0.457 to 1.322, as quoted | resolved |
| m5 pilot numbers in docs | `validation-methods.md` now points to the study | resolved |
| m6 L1 at `n = 1000`, joint estimate, control (b) | stated; 0.4^4 = 0.026 and 0.75^4 = 0.32 match "0.03 to 0.3" | resolved |
| N1 progress | reworded | resolved |
| N2 SE condition in True status | moved | resolved |
| N3 "strong evidence" | 2.1, section 3, section 7, `SCOPE_SENTENCE`, `validation-methods.md` | resolved |

## Checks that hold

- `_band_place` is consistent with how `band_readings` sets `inside`. The bias reading uses
  `abs(bias) + half <= 0.2 sd`, and the ratio and coverage readings use closed band edges. An
  inside reading is never labelled outside. A reading labelled outside has its interval wholly
  beyond an edge. An interval that only touches an edge reads "not shown inside", and so does a
  reading made non-inside by floating-point rounding. Both are correct.
- No other code reads the old "outside" label. A grep of `src/cleverly/validation`,
  `_summary` and `assessment.py` finds no consumer of the detail string.
- `pytest -q tests/unit/test_learner_assessment.py tests/unit/test_generated_outcome_refutation.py
  -k band`: 4 passed. The crossing witness is the pilot's own P-ok interval
  `[-0.003, 0.202]`, and both wholly-outside sides are witnessed.
- The review 13 numbers that rev 16 quotes (SE ratios 0.82 to 0.90 and 0.77 to 0.83; 24 of 40
  flagged; signed mean +0.088 with SE 0.065; SD 0.41; 16 of 40 negative; P-ok 2 of 16) match
  review 13.
- The SE-condition options are judged against the right quantity, the point ratio at cell 3's
  `n`, and the ratio is printed at both `n`. The propensity exponent is declared not to be a lever.
- The P-mis prediction is now stated for L1 at `n = 1000`, with the joint four-cell estimate and
  "a red P-mis result is the expected outcome". That is honest, and the agreement rule is kept.

## Findings

### M1 (major). The recommended answer to "merge Part A with a published red P-mis cell" has no reason and no condition, so it pre-commits to shipping whatever cell 1 reads. Section 1 still contradicts it

Location: section 5, cell 1, "recommended: merge, with the red cell published and the claim
worded to it"; section 1, "What ships", `plan.md:75-76`.

Review 13 M1 objected that "a ship decision is also not the remediation's to make in advance".
Rev 16 moves the decision to Eric, which is right. But it recommends the same unconditional
answer, and the plan follows that recommendation in the meantime. No reason is recorded. The
recommendation holds whether P-mis agrees on 29 of 30 samples or on 10 of 30. Those are very
different tools:

- At 29 of 30, the plasmode catches a clearly misspecified pipeline almost always. The
  understatement the scope sentence already discloses is the only finding.
- At 10 of 30, the learned plasmode misses a pipeline with a true bias of 1.66 SD two times in
  three. That is the tool's core sensitivity claim failing, not a disclosed limit.

A recommendation from the tool's purpose has to separate these two cases. Part A's purpose is to
let a user see a learner problem on a law like their data. A rate tied to the docs' claim would
do it, chosen now and not from the 7-sample pilot. For example: "the docs claim the plasmode
fails a clearly misspecified pipeline in at least X of samples", with X set from that claim.
Rev 16 also leaves the claim-level statement to Eric. So the merge recommendation and the claim
level are one decision, and the merge recommendation is currently made without the level that
would justify it.

Rev 16 also did not amend section 1. "Each part merges only after its Python studies pass" still
reads as an absolute rule. Cell 1 says the merge is Eric's decision because of that sentence, and
the plan follows "merge" in the meantime. An implementer who reads section 1 sees no exception.

Fix:

1. State the recommendation's reason from the purpose, and make it conditional. Merge with a
   published red P-mis cell only if the diagnosis finds no defect, and only if the measured
   agreement rate (its 95% interval) and the confident-fail separation from P-ok support a claim
   the docs will make. Otherwise, hold the learned plasmode out of Part A's merge, or ship it as
   readings without a verdict. Put the merge question and the claim level to Eric as one
   question. Record that the level comes from the claim, not from the pilot.
2. Amend section 1, "What ships": name the red-cell route as the only way a part merges with a
   red cell, and name the question as open with Eric.

### M2 (major). P-slow will very likely miss its flag target under either SE condition. The SE question put to Eric is then moot, and the flag-or-reading question that matters is deferred

Location: section 5, pipelines (P-slow, "What the flag reads", "SE condition"); True status
(P-slow, fallback); cell 3.

I ran the shipped drift tool (review 13's `drift.py`, `cells.drift_sample`, L1, `n = 1000`,
`tau = 0.1`, 40 share draws at most) on 60 data sets of P-slow at each of three `b`, seeds 20,000
to 20,059. The 40 data sets at `b = 0.3` overlap review 13's. I also ran 24 data sets of P-ok,
seeds 20,000 to 20,023, which overlap review 13's 16.

| pipeline, `b` | flagged | 95% CP | mean signed `Delta(1/2)` (SE) | between-set SD | mean `\|Delta\|` | negative | flagged and negative |
| --- | --- | --- | --- | --- | --- | --- | --- |
| P-slow, 0.2 | 41 / 60 | 0.55 to 0.80 | +0.144 (0.067) | 0.52 | 0.46 | 24 | 13 |
| P-slow, 0.3 | 41 / 60 | 0.55 to 0.80 | +0.080 (0.055) | 0.43 | 0.36 | 23 | 17 |
| P-slow, 0.4 | 36 / 60 | 0.47 to 0.72 | +0.122 (0.057) | 0.44 | 0.35 | 23 | 11 |
| P-ok | 3 / 24 | 0.03 to 0.32 | -0.021 (0.035) | 0.17 | 0.12 | | |

What this shows (a small sample at one law and `n`):

- The flag rate is flat in `b` over 0.2 to 0.4. It sits at 0.6 to 0.7, and every interval's
  upper limit is below the tuning target, 174 of 200 (0.87). The declared lever does not move the
  quantity it is tuned on.
- `tau` must rise from 0.1 for P-ok to reach at most 10 of 200 (P-ok reads 0.125 here and in
  review 13). A higher `tau` lowers P-slow's flag rate further.
- About a third of P-slow's flags fall on the sign opposite to the population trend (11 to 17 of
  36 to 41). The signed mean is positive in every row, as expected from an effect-scale bias that
  falls with `n`. At 200 data sets its interval would very likely exclude 0.
- All three `b` have SE ratios inside condition (a), and only `b >= 0.4` meets condition (b). So
  the choice between (a) and (b) changes which `b` values are admissible, but no admissible `b`
  is likely to reach the target either way.

This is not a reason to change the target, the lever or the band, and this review recommends
none of that. It means the plan's honest record is incomplete:

- Record the likely outcome beside the SE condition: on these measurements, P-slow probably does
  not qualify under either option, and cell 3 runs on P-ok and P-mis. Review 13 M3 asked for the
  likely outcome to be recorded. Rev 16 records only (b)'s consequence for `b`.
- Put the flag-or-reading question to Eric now, with the other two. It is the decision the
  fallback most likely triggers, and it changes what Part A ships (`DRIFT_FLAG_TAU` and the
  flag's wording). Asking it after tuning would mean asking it after the result is known.
- Pin, in the declaration, the things that are not levers: `DRIFT_MAX_DRAWS`, the shares, the
  stopping width, the propensity exponent (already pinned), and the `[0.2, 0.5]` range of `b`.
  Once the target is missed, the natural next move would be to raise the draw cap (which narrows
  the half-width and raises flags) or extend `b`. Either is a new lever chosen after a result.

This finding also bears on the owner question about choice (2). On these numbers, recommendation
(a) is not fitted to make the study pass: it very likely does not change the outcome. Its stated
reason, that the condition was introduced against inflation (rev 14's 3.3 to 3.6), is in the
record before review 13's measurement. That is a reason from purpose. m2 covers what (a) still
needs.

### m1 (minor). The sign check has no rule and no consequence, and P-slow's "clear" status has no threshold

Location: "What the flag reads" ("The sign check is on the mean signed `Delta` against P-ok's,
compared with ..."); True status, P-slow.

Review 13 M4 proposed a rule: the signed mean's 95% interval excludes 0, or at least does not sit
on the wrong side. Rev 16 states what is compared but not what passes, and not what happens on a
fail. "Against P-ok's" is unclear: is it a difference test, or a check on each pipeline
separately? P-slow's status, "the effect-scale bias falling from `n = 1000` to `n = 4000`", also
has no confidence rule. It has no materiality condition either: any consistent pipeline's bias
falls, including P-ok's. A positive control for drift needs a remainder that matters in SE units
at `n = 1000`. P-slow's is 0.60 SD at `b = 0.3`, so this is easy to state and to meet.

Fix: make both entry conditions with stated levels, chosen now. (i) The direct-simulation bias
at `n = 1000` lies outside the bias band, and the effect-scale fall from 1000 to 4000 has a 95%
interval above 0. (ii) The tuning set's mean signed `Delta(1/2)` has a 95% interval that excludes
0 on the side the bias change predicts. A fail of either is the fallback.

### m2 (minor). Condition (a) has no lower guard, and a short SE raises `Delta` in SE units, which helps the positive control. The plan should print that, not leave it implicit

Location: True status, P-slow, option (a).

`Delta` is divided by the fit's SE. At a ratio of 0.83, P-slow's `Delta` is about 1.2 times its
value in units of the true SD. P-ok's (ratio about 1.1) is shrunk. Part of the separation cell 3
measures is therefore SE calibration, not remainder. A real slow pipeline also has a short SE, so
this is representative, and (a)'s reason ("accepts the short SE a real slow pipeline shows") is
sound. But (a) is the more permissive option, and the plan should say in which direction it is
permissive. Print P-slow's SE ratio beside its flag count in cell 3. In the docs, state that a
fit with a short SE flags more readily.

"The recommendation is recorded as taken from the purpose, not from these numbers" is an
attestation that the text cannot carry, because it sits right after the numbers. Instead, cite
where the purpose was first recorded: rev 14's propensity note on the 3.3 to 3.6 inflation.

### m3 (minor). The red-cell paragraph pre-labels the likely diagnosis, its key sentence is ungrammatical, the gaming guard is missing, and the publication policy is not declared

Location: section 5, cell 1, "A red P-mis cell follows the red-cell procedure ...".

- "With no defect, the expected diagnosis if the understatement is the learned law's smoothness,
  the cell is published red" does not parse. It seems to classify "smoothness" as no defect.
  Review 13 M1 said that question is open: generators too smooth to carry L1's interactions could
  be a design defect. Say "With no defect found" and drop the expected diagnosis. Or name both
  readings, as review 13 did.
- Review 13 M1 fix 1 asked for the guard on the fix route: a richer generator chosen for realism
  reasons is allowed, and one chosen because P-mis then fails is not (method-benchmarking,
  "Never game a test"). It is not in rev 16.
- Method-benchmarking (`:500`) sets `publication_policy="reporting"` "when a red scientific
  result is part of the declared evidence". Rev 16 calls red the expected outcome, so the
  declaration should state the study's publication policy before the first run, and not choose it
  after the verdict.

### m4 (minor). The three-place wiring at the three report sites is not pinned. A revert of any detail line passes the tests

Location: `refute.py` (`_generated_outcome_test` detail, `:4498-4501`),
`_learned_plasmode.py:400-406`; tests `test_a_band_reading_has_three_places` and
`test_every_band_sentence_is_stated_for_the_side_the_reading_fell_on`.

Both tests call `_band_place` and `_band_sentence` on `SimpleNamespace` readings. No test asserts
on a report's `detail` or `sentences` with a crossing interval. A grep for "not shown inside" in
`tests/` finds only the helper test. So reverting a call site to
`'inside' if item.inside else 'outside'` (the M2 defect) would pass. The registry test also covers
only the `generated_outcome` and `plasmode` rows, not the `learned_plasmode` row
(`_interpretation.py:2020`), although `_band_sentence`'s docstring names all three.

Fix: add one report-level witness per instrument family, with a monkeypatched reading whose
interval crosses an edge. Assert "not shown inside" in the detail and in the licensed sentence.
Add `learned_plasmode` to the registry loop. These are cheap, and they are the deliberate-mutation
control that CLAUDE.md asks for.

### m5 (minor). The per-data-set reading of the flag sits only in section 5. Section 2.3 and cell 3, which feed the report and docs, still read the flag through the population power law

Location: 2.3, "Flag, read on `Delta(1/2)` directly" ("a flag means the vanishing part of the
remainder is at least 0.1 SE at this `n` ..."); cell 3, "(status: vanishing remainder)".

Review 13 M4 asked for the sentence "in 2.3 or cell 3". Rev 16 put it in the pipelines paragraph.
2.3's reading assumes `V(m) = C m^-b`, a population remainder. A third of P-slow's flags have the
opposite sign to that trend, so for those data sets the printed extrapolation is negative. Add
the per-data-set sentence to 2.3 and to the tool's reading text: the flag reads this data set's
drift, and its sign can differ from the trend. Tie cell 3's status label to the quantity read.

### N1 (nit). "trains them on a half share without `_TrainingShare` (as the tool does, so `k` is the full-`n` value ...)"

The parenthesis reads as "the tool also works without `_TrainingShare`". Reorder it: "builds the
learners at the full `n`, as the tool does, and trains them on a half share in study code, not
through `_TrainingShare`".

### N2 (nit). `SCOPE_SENTENCE` omits the SE understatement that section 7 and `validation-methods.md` state

`validation-methods.md` and section 7 say that a standard error that is too small can read less
short, so neither a pass nor a reading's size bounds the error. `SCOPE_SENTENCE` speaks only of
bias. The pilot's P-ins read 0.67 to 0.71 against a true ratio of 0.49, so the printed sentence
should carry the SE half too, or section 3's row should say why it does not.

## Commands

```
cd /home/user/cleverly-beta-plans
git diff f7b0abbf origin/main -- rows/X130/plan.md rows/X130/progress.md

cd /home/user/cleverly-tmle
git show 337b2d89 668f8665
.venv/bin/python -m pytest -q tests/unit/test_learner_assessment.py \
  tests/unit/test_generated_outcome_refutation.py -k band                       # 4 passed
.venv/bin/python <scratchpad>/r13/drift.py 60 0.2,0.3,0.4 P-slow                # M2, about 2 min
.venv/bin/python <scratchpad>/r13/drift.py 24 0.3 P-ok                          # M2, about 5 min
```

`<scratchpad>` is `/tmp/claude-0/-home-user/91f844e2-714d-5482-bec5-e29e143ef09e/scratchpad`. The
outputs are in `<scratchpad>/r14/` (`drift_pslow.txt`, `drift_pok.txt`). The script sets
`laws.SLOW_EXPONENT` per process and changes no study file.

## Remediation (rev 17)

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| M1 | adopted, with a decision to Eric | 1 (What ships), 5 cell 1 | The merge question is conditional: a claim rule from the docs' "usually" (pooled Clopper-Pearson lower bound of P-mis agreement at least 0.8, 105 of 120), with merge when no defect is found and the rule holds. Put to Eric with alternatives; rev 16's card withdrawn. "What ships" names the exception. |
| M2 | adopted, with a decision to Eric | 5, True status; cell 3 | Review 14's flag rates are recorded and P-slow's failure to qualify is stated as expected; non-levers pinned; the flag-or-reading question goes to Eric now (recommended: reading). The SE question is withdrawn as moot. |
| m1 | adopted | 5, True status | P-slow entry (i) bias outside the band at `n = 1000` and an effect-scale fall with interval above 0; (ii) the signed mean `Delta(1/2)` excludes 0 on the predicted side. A fail is the fallback. |
| m2 | adopted | 5, True status; cell 3 | The condition's purpose is cited to rev 14; it is stated as the more permissive reading and in which direction; SE ratios printed beside flag counts; docs say a short SE flags more readily (`b876ece8`, `nuisance-learners.md`). |
| m3 | adopted | 5, cell 1 | Both diagnoses named, neither presumed; the realism-not-outcome guard on a richer generator; `publication_policy="reporting"` declared before the first run. |
| m4 | adopted | none (code) | `b876ece8`: report-level witnesses for the learned plasmode and the generated outcome move a reading across and beyond the edge and check the detail line (a reverted call site fails); the registry loop covers `learned_plasmode`. |
| m5 | adopted | 2.3; code | 2.3 and the tool's drift reading and `would_show` say a flag reads one data set's drift and a short SE flags more readily. |
| N1 | adopted | 5, pipelines | Reworded. |
| N2 | adopted | none (code) | `SCOPE_SENTENCE` carries the SE half. |
