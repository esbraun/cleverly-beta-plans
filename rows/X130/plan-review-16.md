# X130 plan review 16 (rev 18)

**Verdict: amend then implement.** No blockers, 2 majors. Both are on the new separation rule.
Rev 18 resolves review 15's M2 in form: the rule now counts confident fails, separates P-mis from
P-ok per cell and pooled, and the nominal-tool control must fail it. The rule itself is well
defined and computable from cell 1's planned runs. Code commit `274c4436` is correct.

The two majors:

- The two mutation controls attached to the rule are not built to fail it. Control (c), "intervals
  widened threefold", still leaves the large P-mis readings confidently outside. On the pilot's own
  readings it would pass the rule at the recommended level. Control (b) is read against separation
  through a readability condition that was calibrated for the 30-of-30 agreement floor.
- The recommended level moved from 0.8 to 0.5 in this rev, although review 15 said not to change
  the level. The provenance paragraph does not say so. It attests that the pilot's *agreement*
  model was not used, but the pilot quantity that bears on the new event is its confident-fail
  share, which was known.

I read rev 18 on plans `origin/main` (`cdb60375`), diffed it against rev 17 (`5862c670`), and read
review 15 with its remediation table. In cleverly-tmle I read branch `claude/project-thread-2q1eja`
at `274c4436`, `EquivalenceBands` (`_readings.py:298-300`) and the pilot in
`/mnt/project-files/x130/study-pilot/`. Reviewer: Opus plan review, 2026-11-30.

Counts: **0 blockers, 2 majors, 4 minors, 2 nits.**

## Review 15 findings: status

| finding | rev 18 / `274c4436` | status |
| --- | --- | --- |
| M1 provenance of the claim level | history stated plainly; `L` to Eric with 0.5, 0.8 or all-green; power curve deferred to the declaration | partly resolved. Rev 17's history is now honest. Rev 18's own level change is not disclosed, and the curve Eric needs is not in the plan (M2, m4) |
| M2 no separation from P-ok | confident-fail event; per-cell and pooled Clopper-Pearson separation; control (c); nominal tool must fail separation | resolved in the rule. The new controls are defective (M1) |
| m1 licence sentence unpinned | `274c4436` | resolved (see checks) |
| m2 two sign checks; whose `Delta` | stale sentence points to entry (ii); (ii) reads study-code refits; the tool's `Delta` is compared | mostly resolved. The comparison has no stated rule (m1) |
| m3 SE question is a prediction | returns to Eric below a ratio of 0.85 | resolved (wording nit N2) |
| m4 drift interim state and "reading" | Part A waits; counts gate nothing under "reading" | mostly resolved. The text changes for "reading" are not named, and cell 3's body still says it reads P-ok's ceiling (m3) |
| m5 pooling scope and fail branch | per-cell rule and docs rates; withdraw or redesign | resolved |
| N1, N2, N3 | | resolved. The progress note still carries rev 17's false source (m2) |

## Checks that hold

- **The separation rule is well defined and computable.** Cell 1 runs 80 P-ok and 30 P-mis samples
  per law and `n`, with intervals on both generators, so each sample's confident-fail indicator is
  known. Per cell, P-mis's two-sided 95% Clopper-Pearson lower bound is compared with P-ok's upper
  bound. P-ok's upper bound at 80 samples is 0.045 at 0, 0.106 at 3, 0.218 at 10 and 0.262 at 13
  confident fails. P-mis then needs 5, 8, 12 and 14 of 30. Pooled, P-ok's upper bound at 320
  samples is 0.012 at 0 and 0.095 at 20. The level needs 72 of 120 at `L = 0.5` (lower bound
  0.5066) and 105 of 120 at `L = 0.8`. The confident-fail event is the same one that P-ok's
  false-alarm rule counts, so both pipelines are read on one event.
- **The nominal-tool control is deterministic.** Readings at nominal values with the sample's own
  widths can never lie wholly outside a band. So P-mis's confident-fail count is 0, its lower
  bound is 0, and separation (a) fails in every cell.
- **The rule's direction is not loosened.** The agreement floors stay at 30 of 30, the agreement
  cells are still published red, and `reporting` is still declared before the first run. The
  separation requirement is new and only adds conditions. The level is discussed in M2.
- **The rev 17 provenance is now honest.** "No doc makes a claim ... Rev 17 wrote a claim and its
  level together after the pilot" is accurate. I confirmed in review 15 that no doc carries the
  claim.
- **`274c4436` is correct.** The requested run passes:
  `pytest -q tests/unit/test_learned_law.py tests/unit/test_generated_outcome_refutation.py -k
  crossing` gives 2 passed. I patched the module the call sites use
  (`sys.modules["cleverly.validation.refute"]._band_sentence`) with three mutations: identity,
  every non-inside reading read as "lies outside", and every non-inside reading read as "is not
  shown inside". All three fail both tests. Review 15's m1 plugin was itself wrong, as the commit
  message says. `import cleverly.validation.refute as r` binds the `refute` *function* that the
  package re-exports, not the module, so the patch never reached the code. With that import, the
  same mutations pass. So the finding was right only by accident: before `274c4436`, no sentence
  printed at 10 draws.
- **The resolved minors hold.** The `b` grid (0.2, 0.23, ..., 0.5, with 0.29 and 0.32 beside the
  start) agrees with the non-levers line. Entry (i) now says "wholly outside" and "magnitude". The
  SE-question return is stated. Part A waits if the drift fallback triggers before Eric answers.
  Section 3's scope-sentence row carries the SE half. 2.3 credits review 14.

## Owner questions

**(1) Level `L`.** I recommend no value. Eric should see both curves before he chooses (exact
binomial, 120 samples):

| true confident-fail rate | 0.5 | 0.55 | 0.6 | 0.65 | 0.7 | 0.75 | 0.8 | 0.85 | 0.875 | 0.9 | 0.95 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| pass, `L = 0.5` (72 of 120) | 0.02 | 0.16 | 0.54 | 0.89 | 0.99 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| pass, `L = 0.8` (105 of 120) | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.02 | 0.27 | 0.57 | 0.86 | 1.00 |

He should also see what the pilot says about this event (M2): about 6 of 7 confident fails on L1 at
`n = 1000` (95% interval 0.42 to 0.996). The form of the question is right. The basis for the
recommendation needs M2's disclosure.

**(2) Drift as a reading.** Nothing in rev 18 changes review 15's assessment. Reasoned from the
purpose, the recommendation stands. It removes a sensitivity claim that the study cannot support,
and it loosens no rule.

## Findings

### M1 (major). Neither mutation control attached to the separation rule is built to fail it. On the pilot's readings, control (c) would pass the rule at the recommended level

Location: section 5, cell 1, "Separation rule and merge condition" (control (c)), and the next
bullet (control (b) read against separation).

**Control (c).** Every interval is tripled about its point reading. A bias reading's 95%
half-width at 400 draws is about 0.10 SD (seed 101's rough interval `[0.024, 0.229]` has a
half-width of 0.1025). The band is ±0.20 (`_readings.py:298`). Tripled, a bias reading still fails
confidently when `|reading| > 0.20 + 0.31 = 0.51` SD.

The pilot's P-mis rough readings are in `pmis-extra.jsonl` and `pilot.jsonl`: 1.322, 0.457,
0.478, 0.526, 0.613, 0.564 and 0.127. Of these, 1.322, 0.526, 0.613 and 0.564 exceed 0.51. Seed
201's rough coverage of 0.77 also stays below 0.88 with a tripled half-width of about 0.063. So
about 4 of 7 samples, a rate near 0.57, still fail confidently under the control. That is on the
hardest cell. The `n = 4000` cells carry 2.78 SD of true bias, and their readings should sit
further out.

Meanwhile P-ok's confident fails fall toward 0, because tripling widens P-ok's intervals too, and
its upper bound falls toward 0.045. So under the mutation:

- Separation (a) needs only 5 of 30, and is expected to pass in every cell.
- Level (b) at `L = 0.5` passes with probability 0.54 at a pooled rate of 0.6, and about 0.99 at
  0.7.

The control "must fail (a) or (b)", and on this evidence it is more likely than not to pass at the
recommended `L`. It is expected to fail only at `L = 0.8`. A passing control is a red cell, so it
would red a correct tool, or else its verdict would be ignored. The stated reason is "a tool that
never fails confidently separates nothing". That reason describes review 15's mutation, intervals
widened past their band edges. It does not describe a threefold widening, which still fails
confidently wherever the reading is large. The remediation table does not say why rev 18 changed
review 15's mutation.

**Control (b) against separation.** Rev 18 reads control (b) against (a) "where control (b)'s
readability condition holds". That condition is P-mis's direct-simulation *fail* share with bias
at zero, read only when its bootstrap upper bound is at most 0.7. It was derived for the agreement
rule, which needs 30 of 30. Separation needs only 5 to 14 of 30 confident fails.

On L1 the condition holds (shares 0.31 and 0.48), so the control is read. But a confident-fail
share with bias at zero of even 0.2 to 0.3, from SE-ratio or coverage readings, gives an expected
6 to 9 of 30. That passes (a) whenever P-ok has at most about 1 to 3 confident fails. The plan
neither computes that share nor sets a threshold for it. There is a second problem: a tool that
reads bias as 0 and still separates P-mis on its other readings is not obviously defective for
this rule. So the control's premise needs stating before it can gate anything.

Fix. Do not weaken the separation rule. Repair the controls:

1. Control (c) becomes the mutation that review 15 named: each interval widened until it reaches
   its band's nearer edge from the point reading, so that no reading can lie wholly outside. Its
   failure of (a) is then implied by the mutation, as for the nominal tool. If rev 18 wants a
   sensitivity-margin reading such as "how many confident fails survive a threefold widening",
   print it with no rule and record the pilot-based prediction above.
2. Control (b) against separation is either dropped or given a readability condition of its own.
   Compute P-mis's *confident-fail* share with bias at zero from its direct simulation. Read the
   control only where the predicted probability that (a) passes under the mutation, at P-ok's
   measured upper bound, is small (for example at most 0.05). Otherwise print it and do not read
   it. State which readings the control is meant to silence.

### M2 (major). The recommended level moved from 0.8 to 0.5 in the rev that review 15 asked not to change it. The provenance does not say so, and it attests to the wrong pilot quantity

Location: section 5, cell 1, "Separation rule and merge condition"; review 15 remediation row M1;
`progress.md`.

Review 15 M1 fix 3 said: "Do not change the level in response to this finding. The level is
Eric's to set". Rev 18 changed the recommendation from 0.8 to 0.5 and made 0.8 the alternative. A
new event (confident fail instead of non-pass) can justify a fresh level, but the change has to be
disclosed. The provenance paragraph covers only rev 17's history.

Rev 18 also says: "The pilot's model (agreement 0.97 to 0.99) is not used to set `L`". This is the
kind of attestation that review 15 M1 said the text cannot carry. It also names the quantity that
no longer matters. The rule now counts confident fails. The pilot's evidence on that event was
recorded in cell 1's pilot paragraph, and review 15 called it "the kind of number to record". That
evidence is about 6 of 7 samples (seeds 201 to 206 inferred from rough bias readings of 0.46 to
1.32 SD; seed 101 crossing), and it was known when 0.5 was recommended.

Here is what that evidence implies. Near the pilot's rate (0.85 to 0.9), `L = 0.8` passes with
probability 0.27 to 0.86, while `L = 0.5` passes with probability about 1. The combination that is
now recommended passes on the pilot's model with probability about 1, as rev 17's rule did. The
stricter event was offset by the lower level.

That may be the right choice. "Catches a clearly misspecified pipeline more often than it misses
it" is a reason from the purpose. But Eric is again being asked to adopt a level on an incomplete
account of where it came from. The reason "the least a check worth running must do" is asserted,
not argued.

Fix:

1. State that rev 18 moved the recommendation from 0.8 to 0.5 at the same time as it changed the
   event. Record that the pilot's confident-fail evidence (about 6 of 7, interval 0.42 to 0.996)
   was known.
2. Replace "the pilot's model ... is not used to set `L`" with the prediction for the confident-
   fail event under each offered level, recorded as a prediction and not used to choose.
3. Do not change the level in response to this finding. Present the options neutrally or give a
   purpose-based argument for the recommendation. That argument should say what a user is told
   when no confident fail appears on a misspecified pipeline, at each level.

### m1 (minor). The tool-versus-study `Delta` comparison has no rule

Location: True status, P-slow entry (ii): "The tool's own `Delta` is compared with the study
code's on the same data sets, so a sign defect in the tool shows as a disagreement and is
diagnosed as a red cell."

The text does not say what "disagreement" is or which cell goes red. Candidate meanings are an
exact equality under shared seeds, a sign agreement per data set, or the tool's mean inside the
study's interval. The comparison runs on the tuning set, before cell 3, and the fallback can remove
P-slow from cell 3's rules. So "a red cell" has no declared home.

Fix: state the comparison and its tolerance. Name the cell or the pre-run finding that a
disagreement produces, and say that it stands whether or not P-slow qualifies.

### m2 (minor). The progress note still repeats rev 17's false source

`progress.md`'s rev 17 sentence still reads "(P-mis agreement's pooled lower bound at least 0.8,
from the docs' 'usually')". Review 15 M1 fix 3 asked for it to be corrected. The new rev 18
sentence is accurate, but the history sentence still asserts a source that does not exist.

Fix: amend the rev 17 sentence, for example "(... at least 0.8, a level chosen after the pilot;
review 15 found its stated source did not exist)".

### m3 (minor). The "reading" outcome of the drift decision is half-specified

Location: True status, fallback; cell 3 ("If P-slow did not qualify ... the cell reads P-ok's
ceiling and P-mis's blind spot"); section 1 item 4; 2.3.

Review 15 m4 asked which text changes in section 1 item 4, 2.3 and `nuisance-learners.md` ("a
flagged drift says ...") if drift ships as a reading. Rev 18 does not say. Cell 3's own bullet
still reads P-ok's ceiling unconditionally, while True status says that under "reading" the counts
"gate nothing".

Fix: add "unless drift ships as a reading (True status)" to cell 3's fallback bullet, and list the
three passages that change.

### m4 (minor). The plan defers to the declaration the numbers Eric needs now

The plan says that "the declaration prints the rule's pass probability" and does not state the
counts (72 and 105 of 120) or the curve. Eric's decision is being made now, from the plan. Put the
two rows of the owner-question table above into the plan, next to the options.

### N1 (nit). Labels collide

The rule's parts are labelled (a) and (b), and so are the mutation controls (a), (b) and (c), in
the same bullet list. "The nominal-tool control (a) above must fail (a)" and "control (b) ...
that (a) fails" are hard to parse. Name the rule's parts "separation" and "level".

### N2 (nit). A broken parenthetical

`plan.md:917-920` ends the SE-question parenthetical with "... that goes back to him before the
run, below): it accepts ...". The text cannot tell whether "below" refers to the fallback or to the
condition. Close the parenthetical before the new clause.

## Commands

```
cd /home/user/cleverly-beta-plans
git diff 5862c670 origin/main -- rows/X130/plan.md rows/X130/progress.md

cd /home/user/cleverly-tmle
git show 274c4436
.venv/bin/python -m pytest -q tests/unit/test_learned_law.py \
  tests/unit/test_generated_outcome_refutation.py -k crossing          # 2 passed
PYTHONPATH=<scratchpad>/r16/plug .venv/bin/python -m pytest -q -p revert_a \
  tests/unit/test_learned_law.py tests/unit/test_generated_outcome_refutation.py -k crossing
                                                         # 2 failed (also revert_b, revert_c)
```

`<scratchpad>` is `/tmp/claude-0/-home-user/91f844e2-714d-5482-bec5-e29e143ef09e/scratchpad`.
Each plugin sets `sys.modules["cleverly.validation.refute"]._band_sentence` to a mutation:
identity (`revert_a`), every non-inside reading read as "lies outside" (`revert_b`), and every
non-inside reading read as "is not shown inside" (`revert_c`). The Clopper-Pearson bounds and pass
probabilities are from `scipy.stats.beta` and `binom`. Control (c)'s prediction uses the pilot's
point readings in `pmis-extra.jsonl` and `pilot.jsonl`, with the bias band ±0.20 and seed 101's
half-width of 0.1025.

## Remediation (rev 19)

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| M1 | adopted | 5, cell 1 | Control (c) replaces each interval with one containing its whole band, so no confident fail remains and separation fails with certainty; the nominal tool must fail separation; control (b) is printed only against separation (its readability condition was set for the agreement floor). |
| M2 | adopted | 5, cell 1; progress.md | Rev 18's lowering of the level is disclosed with the pilot's confident-fail figure; the plan states both power curves and the counts; the declaration carries 0.8 (the level first proposed, and the stricter) until Eric sets `L`; the card to Eric shows both. |
| m1 | adopted | 5, True status | The paired tool-versus-study `Delta` difference has a rule (its 95% interval contains 0) that turns cell 3 red, read first. |
| m2 | adopted | progress.md | The false source is named as such. |
| m3 | adopted | 5, True status; cell 3 | The text that changes if drift ships as a reading is named; cell 3's P-ok and P-slow rules are read only while drift is a flag. |
| m4 | adopted | 5, cell 1 | Counts and both power curves are in the plan. |
| N1 | adopted | 5, cell 1 | The rule's parts are named "separation part" and "level part". |
| N2 | adopted | 5, True status | Parenthetical repaired. |
