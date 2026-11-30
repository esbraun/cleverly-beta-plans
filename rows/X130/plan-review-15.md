# X130 plan review 15 (rev 17)

**Verdict: amend then implement.** No blockers, 2 majors. Both majors are on the P-mis claim rule.
Rev 17 resolves review 14's M2 and most of its minors. The drift decision is reasoned from the
tool's purpose and removes a claim rather than loosening a rule. Code commit `b876ece8` is correct.
Its new witnesses pin the detail line, but not the licence sentence that review 14 m4 also asked
for.

The claim rule's form is sound: it is a claim-level condition on the red-cell route that
method-benchmarking already allows. The agreement rule itself is kept and published red, so the
study rule is not loosened. The rule has two defects:

- Rev 17 says the level comes from "the word the docs use". The docs do not use it. "Usually"
  appears in no doc page, no code and no other part of the plan. Rev 17 wrote the claim sentence
  and its level together, after the pilot had modelled agreement at 0.97 to 0.99.
- The rule counts the band rule's non-pass, which a valid pipeline also shows often. It has no
  separation from P-ok, so a tool that fails every sample passes it. Review 14 M1 asked for that
  separation, and rev 17 dropped it.

I read rev 17 on plans `origin/main` (`5862c670`), diffed it against rev 16 (`97928e48`), and read
review 14 with its remediation table. In cleverly-tmle I read branch `claude/project-thread-2q1eja`
at `b876ece8`, the uncommitted study modules, `docs/development/method-benchmarking.md` ("Red
cells", publication policy) and the pilot in `/mnt/project-files/x130/study-pilot/`.
Reviewer: Opus plan review, 2026-11-30.

Counts: **0 blockers, 2 majors, 5 minors, 3 nits.**

## Review 14 findings: status

| finding | rev 17 / `b876ece8` | status |
| --- | --- | --- |
| M1 unconditional merge recommendation; section 1 | conditional merge on a pooled claim rule; section 1 names an exception; to Eric with alternatives | partly resolved. The conditional form, both diagnoses, the gaming guard and section 1 are fixed. The claim's stated provenance is wrong (M1 below). The confident-fail separation from P-ok that review 14 asked for is missing (M2 below) |
| M2 P-slow will likely miss; flag-or-reading deferred | likely outcome recorded before tuning with review 14's numbers; non-levers pinned; flag-or-reading to Eric now; SE question withdrawn | resolved. The interim state and what cell 3 reads under "reading" are open (m4). "Moot" is a prediction (m3) |
| m1 sign check, P-slow status | entry (i) and (ii) with levels | mostly resolved. The rev 16 sign-check sentence is left beside (ii), and (ii) does not name which `Delta` it reads (m2) |
| m2 permissive direction of (a) | direction stated; purpose cited to rev 14; SE ratios printed; docs sentence | resolved |
| m3 red-cell paragraph | both diagnoses, guard, `reporting` declared before the first run | resolved |
| m4 wiring unpinned | report-level detail witnesses for both families; `learned_plasmode` in the registry loop | partly resolved. The licence-sentence wiring is still unpinned, which I confirmed by mutation (m1) |
| m5 per-data-set reading | 2.3, the tool's reading and `would_show`, `nuisance-learners.md` | resolved (attribution nit N1) |
| N1 wording | reworded | resolved |
| N2 SE half | `SCOPE_SENTENCE` carries it | resolved in code. Section 3's row is stale (N2) |

## Checks that hold

- **105 of 120.** Clopper-Pearson lower bounds are 0.7925 at 104 of 120 and 0.8022 at 105, so 105
  is right. The 0.5 alternative needs 72 of 120 (0.5066; 71 gives 0.4982). The plan does not
  state that count, and it should.
- **Review 14's numbers are quoted correctly.** P-slow's flag shares are 41/60, 41/60 and 36/60
  (0.60 to 0.68). Their Clopper-Pearson upper bounds are 0.797, 0.797 and 0.724, all at or below
  0.80. P-ok flagged 3 of 24.
- **The red-cell route matches method-benchmarking.** The no-defect route there is "publish the
  cell red under `reporting`, with an owner row". So the section 1 exception is a route the
  project already has. The claim rule adds a condition on that route and does not remove one.
- **Nothing is loosened to make a study pass.** The agreement floors (30 of 30) are kept. P-slow's
  target, `tau`'s ceiling and the bands are unchanged. The new P-slow entry conditions (i) and (ii)
  add requirements. The pinned non-levers (shares, draw rule, propensity `k`, `b`'s range and
  step) close the after-the-result moves that review 14 named.
- **`b876ece8` is correct.** `_band_place` and `_band_sentence` are unchanged. The scope sentence,
  the drift `would_show` and reading text, the opt-in `would_show` and `nuisance-learners.md` say
  what 2.3 and section 7 say. The requested run passes:
  `pytest -q tests/unit/test_learned_law.py tests/unit/test_generated_outcome_refutation.py -k
  "crossing or every_band_sentence"` gives 3 passed. The detail witnesses do catch both reverts:
  "`outside` for every non-inside reading" fails the shift-0 case, and "`not shown inside` for
  every non-inside reading" fails the shift-0.5 case. One `refute` test covers the `plasmode` and
  `generated_outcome` detail lines, because they share one code path (`refute.py:4498-4503`).

## Owner questions

**(1) P-mis claim rule.** Reasoned from the claim and the purpose:

- *The form, yes.* A claim-level condition decides whether a red agreement cell still supports
  what the docs will say. It is the right shape for the no-defect route.
- *The level, no.* The level is not fitted in the narrow sense. At the pilot's modelled agreement
  of 0.97 to 0.99, the pooled rule passes with probability about 1.00. The rule only bites below
  about 0.9: it passes at 0.9 with probability 0.86, at 0.875 with probability 0.57 and at 0.85
  with probability 0.27. So 0.8 is not set just under the expected rate.
- *The provenance is wrong.* The text "taken from the word the docs use, not from the pilot"
  claims a source that does not exist (M1). It was chosen after the pilot was known.
- *The event counted is the wrong one (M2).* It cannot tell the tool from one that fails
  everything.
- *Advice for Eric.* Decide on a corrected statement of the rule, not on the current one.

**(2) Drift as a reading.** Reasoned from the purpose, yes. The study would not have shown that the
flag finds a slow pipeline at the declared rate, so shipping the flag would be a verdict with no
measured sensitivity. Shipping the reading removes that claim. The recommendation is made before
tuning and does not depend on the tuned numbers. The alternative ("keep the flag and quote the
measured rates") is a fair one to offer. m4 covers what the plan leaves undefined.

## Findings

### M1 (major). The claim rule says its level comes from the docs' word "usually", but no doc says it. The claim and its level were written together in rev 17, after the pilot

Location: section 5, cell 1, "Claim rule and merge condition"; review 14 remediation row M1;
`progress.md`.

Rev 17 says: "The docs' claim about P-mis is 'the plasmode usually fails a clearly misspecified
pipeline', where 'usually' means at least 4 in 5, a level taken from the word the docs use, not
from the pilot."

I searched for the claim and the word. `git grep` at `b876ece8` over `docs/` and `src/` finds no
such claim. "Usually" appears there only in unrelated sentences. In the plan, "usually" occurs only
on this line, and "clearly misspecified" otherwise appears only in review 14. The docs say the
opposite: `nuisance-learners.md` says that "What no theorem gives is how often that verdict
agrees" with the real law. Section 1, item 1 says only that the tool "may understate that bias".

So rev 17 wrote the claim sentence and chose its level in one edit. That edit came after review 12
had modelled the pilot's per-sample agreement at 0.97 to 0.99, and after "a red P-mis result is
the expected outcome" had been recorded. "Not from the pilot" is the attestation that review 14
m2 warned about: the text cannot carry it. Eric is being asked to adopt a rule on the strength of
a source that does not exist. Two consequences follow:

- The progress note and the remediation table repeat the claim ("from the docs' word
  'usually'").
- The plan offers 0.5 ("more often than not") as the alternative, with no reason why a weaker
  claim would serve the tool's purpose.

Fix:

1. Restate the provenance as it is. The claim sentence is proposed in rev 17 as what the docs will
   say. Its level is a reading of "usually" chosen after the pilot's modelled rate (0.97 to 0.99)
   was known. Record that the level sits well below that rate, so the rule is expected to pass on
   the pilot's model.
2. Give the level's reason from the purpose: the miss rate on a clearly misspecified pipeline (bias
   1.66 SD, coverage 0.54) that would make the tool not worth running. Print the rule's operating
   curve beside it: pass probability 0.27, 0.57 and 0.86 at a true rate of 0.85, 0.875 and 0.9.
   Then Eric can see what "at least 0.8" lets through.
3. Fix the progress note and the remediation table. Do not change the level in response to this
   finding. The level is Eric's to set, and this review recommends no particular value.

### M2 (major). The claim rule counts the band rule's non-pass, which a valid pipeline also shows. With no separation from P-ok, a tool that fails every sample passes it

Location: section 5, cell 1, "Claim rule and merge condition"; the agreement terms ("a single
sample of either that passes both generators turns its cell red"); the printed confident-fail
shares (no rule).

P-mis's agreement is the share of samples that do not pass both generators. A reading not shown
inside counts. `SCOPE_SENTENCE` says that reading "is common even for a valid pipeline", and the
pilot shows it on both sides:

- The single P-ok sample (seed 101, `pilot.jsonl`) has `"passed": false`. Its smooth bias interval
  is `[-0.003, 0.202]` and its rough SE ratio interval is `[1.115, 1.285]`.
- P-mis seed 101 "agreed" only through its rough bias interval `[0.024, 0.229]`. That interval
  crosses the edge and is not a confident fail.

P-ok's direct-simulation SE ratio is 1.089, and the reading's half-width is about 0.069. So the
SE-ratio reading alone will often not be shown inside for P-ok. Without a P-ok comparison, "the
plasmode usually fails a clearly misspecified pipeline" is weak evidence that the tool can tell a
misspecified pipeline from an adequate one.

The gap is also a mutation gap. Take a tool whose intervals are widened past every band edge, or
one that never passes:

- P-ok's false-alarm rule counts confident fails only, so it would read 0.
- P-ok's fidelity rule reads point errors, so it would pass.
- The claim rule would read 120 of 120 and pass.

Mutation control (a), the nominal tool, goes the other way and does not cover this case. CLAUDE.md
asks for a deliberate-mutation control wherever a component can be wrong unseen. Review 14 M1
fix 1 named "the confident-fail separation from P-ok", and rev 17 kept only the agreement rate.
The plan then lets Part A merge on this rule with red cells.

Fix: choose now, from the claim and before any run, one of these rules for the docs' claim. Put
them to Eric as part of question (1).

- (a) The claim is about the event the scope sentence calls evidence. The rule is on P-mis's
  confident-fail share (a reading wholly outside its band, on either generator).
- (b) The claim is about the band verdict, and the rule adds separation. P-mis's non-pass share
  has a 95% lower bound above the 95% upper bound of P-ok's non-pass share in the same cells.

Either way, add a mutation control that the claim rule must fail: "every interval widened past
its band edges", from the cell's own runs, with no new fits. Record each option's predicted
outcome under the pilot's model before the run. Do not choose between them on that prediction.
(The pilot's rough bias readings for seeds 201 to 206, 0.46 to 1.32 SD against a half-width of
about 0.10, suggest that 6 of its 7 samples fail confidently. That is the kind of number to
record, not to choose from.)

### m1 (minor). The report-level witnesses do not reach the licence sentence. Reverting `_band_sentence` at both call sites passes

Location: `tests/unit/test_learned_law.py::test_a_crossing_reading_is_reported_not_shown_inside`,
`tests/unit/test_generated_outcome_refutation.py::test_a_crossing_generated_reading_is_reported_not_shown_inside`;
`refute.py:4460`, `_learned_plasmode.py:397`.

Both tests run `n_replicates=10`, which is below `EquivalenceBands.minimum_draws`. So `calibrated`
is false, no band sentence is appended, and the tests assert on `detail` only.

I loaded a pytest plugin that replaces `refute._band_sentence` with `lambda sentence, reading:
sentence`. That revert is the M2 defect of review 13 at both sentence sites. The two crossing
tests still pass (2 passed). Review 14 m4 asked for the assertion "in the detail and in the
licensed sentence".

Fix: in each test, let the moved reading reach a licensed sentence and assert "is not shown
inside" (shift 0) and "lies outside" (shift 0.5) in `test.sentences`. One way is a lower
`minimum_draws` through the bands the call accepts, or a monkeypatched `_resolve` that licenses
the row. The detail and the sentence then cover the same mutation.

### m2 (minor). Two sign checks now coexist, and entry (ii) does not say whose `Delta` it averages

Location: section 5, "What the flag reads" (`plan.md:896-898`); True status, entry (ii).

Rev 16's sentence is still there: "The sign check is on the mean signed `Delta` against P-ok's,
compared with the change in P-slow's direct-simulation bias". Entry (ii) is a different check: an
interval that excludes 0 on the predicted side, with no P-ok term. Review 14 m1 noted that
"against P-ok's" was unclear, and the two now disagree.

Entry (ii) reads "the tuning set's mean signed `Delta(1/2)`". The tuning set runs the tool under
test. The paragraph above computes the mean `Delta(1/2)` "in study code ... so the reading does
not read the tool under test". If (ii) averages the tool's output, then a sign defect in the tool
fails the entry condition. P-slow then leaves cell 3 by the fallback, and the cell never goes red,
which routes a tool defect away from a red cell.

Fix: delete or replace the rev 16 sentence with entry (ii). State that (ii) reads the study-code
`Delta(1/2)`. Print the tool's own mean beside it, so a disagreement between them is visible.

### m3 (minor). The SE question is withdrawn as moot, but moot is a prediction. If P-slow qualifies only where the stricter condition would exclude it, the permissive choice decides the result

Location: True status, "P-slow's SE must not hide drift".

Review 14 found that the choice "very likely" does not change the outcome. Rev 17 then adopts (a)
and withdraws (b) without Eric. That is acceptable while the prediction holds. The case where it
fails is the one that matters: P-slow reaches 174 of 200 only at a `b` below about 0.4. There, (b)
would have excluded it, and the short SE would have helped the flag count (rev 17 says so).

Fix: one sentence. If P-slow qualifies only at a `b` whose point SE ratio at `n = 1000` is below
0.85, report that to Eric before the run, as the withdrawn question returning. Do not proceed
under (a) by default.

### m4 (minor). The drift decision's interim state and the "reading" outcome are not fully defined

Location: True status, fallback ("Until he answers, the code keeps the flag"); cell 3; section 1
item 4; 2.3.

- For choice (1), the declaration carries the recommended rule until Eric answers. For choice
  (2), the code keeps the non-recommended flag. That is defensible before tuning. But the plan
  does not say what Part A merges with if the fallback triggers and Eric has not answered. State
  it: follow the recommendation (no flag), or Part A waits for the answer.
- Under "reading", cell 3 still "reads P-ok's ceiling". That ceiling is a rule on a flag that no
  longer ships, and `DRIFT_FLAG_TAU`'s tuning has no subject. Say what cell 3 reads and gates in
  that case. For example: the readings and their intervals are printed, P-mis's blind-spot
  sentence is checked, and P-ok's flag rate at `tau` is printed and not read. Also say which text
  changes in section 1 item 4, 2.3 and `nuisance-learners.md` ("a flagged drift says ...").

### m5 (minor). The pooled rule's scope and its fail branch need a sentence each

Location: cell 1, claim rule.

- **Pooling.** The four cells are pooled, and the two `n = 4000` cells carry a larger true bias
  (2.78 SD against 1.66). Pooling over the declared design is legitimate, and per-cell bounds at
  30 samples would almost repeat the 30-of-30 floor (29 of 30 gives 0.828). But a hard cell, L1 at
  `n = 1000`, can sit well below 0.8 inside a passing pool. State that the claim is pooled over
  the study's laws and `n`, and that the docs state each cell's rate with its interval.
- **The fail branch.** "Part A waits and the claim is withdrawn or the tool redesigned" does not
  say whether Part A can merge without the learned plasmode, or with it as readings with no
  verdict. Review 14 M1 fix 1 named those routes. Say which ones are open, or that Eric chooses
  among them.

### N1 (nit). 2.3 credits review 13 with "a third of a slow pipeline's flags on the opposite sign"

Review 13 reported flags "on both signs" (16 of 40 data sets negative). The count of opposite-sign
flags (11 to 17 of 36 to 41) is review 14's. Credit review 14.

### N2 (nit). Stale and loose wording

- Section 3's row for `_learned_plasmode.py` still says the scope sentence covers bias only ("nor
  a bias reading's size bounds the bias"). It now carries the SE half.
- Section 1's exception names "cell 1's P-mis claim rule" as the cell that can go red. The cells
  that can go red are the P-mis agreement cells, and the claim rule is the condition that must
  hold. Say so.

### N3 (nit). P-slow entry and grid precision

- Entry (i): "falls" should read "its magnitude on the effect scale falls". "Lies outside the bias
  band" should say whether the 95% interval lies wholly outside, which is the confident reading.
- The grid "steps of 0.03 over `[0.2, 0.5]`" from `b = 0.3` does not pin the anchor. A grid of
  0.2 plus multiples of 0.03 skips 0.3. State the grid's points.

## Note on the study code

The uncommitted modules (`tests/studies/_learner_assessment_{laws,cells,rules}.py`) do not yet
carry the claim rule, `publication_policy`, the P-slow entry conditions or the pinned non-levers.
`SLOW_EXPONENT = 0.3` is the only lever present. That is expected while tuning. The declaration
commit must add all four before the first run.

## Commands

```
cd /home/user/cleverly-beta-plans
git diff 97928e48 5862c670 -- rows/X130/plan.md rows/X130/progress.md

cd /home/user/cleverly-tmle
git show b876ece8
git grep -n -i "usually" b876ece8 -- docs src            # no P-mis claim
.venv/bin/python -m pytest -q tests/unit/test_learned_law.py \
  tests/unit/test_generated_outcome_refutation.py -k "crossing or every_band_sentence"   # 3 passed
PYTHONPATH=<scratchpad>/r15/plug .venv/bin/python -m pytest -q -p revert_sentence \
  tests/unit/test_learned_law.py tests/unit/test_generated_outcome_refutation.py -k crossing
                                                         # 2 passed with _band_sentence reverted (m1)
```

`<scratchpad>` is `/tmp/claude-0/-home-user/91f844e2-714d-5482-bec5-e29e143ef09e/scratchpad`.
`r15/plug/revert_sentence.py` sets `cleverly.validation.refute._band_sentence` to return the
sentence unchanged. The binomial figures (Clopper-Pearson bounds, pass probabilities of 105 of 120)
are from `scipy.stats.beta` and `binom`.

## Remediation (rev 18)

| finding | decision | section changed | note |
| --- | --- | --- | --- |
| M1 | adopted, with a decision to Eric | 5, cell 1 | The provenance is stated plainly (no doc claim exists; rev 17 wrote claim and level after the pilot). The level `L` is Eric's, reasoned from the check's purpose; the plan offers 0.5 (recommended), 0.8, or all cells green, and prints the rule's power curve. The pilot model is not used to set it. |
| M2 | adopted | 5, cell 1 | The rule counts confident fails, requires P-mis's share to separate from P-ok's per cell and pooled, and adds mutation control (c), intervals widened threefold, which must fail it; the nominal tool must fail separation too. |
| m1 | adopted | none (code) | `274c4436`: the witnesses lower the calibrated minimum to 10 draws and check the licence sentence; a source-level no-op of `_band_sentence` fails both (the plugin route patched a binding the test did not reach). |
| m2 | adopted | 5, pipelines; True status | The stale sign-check sentence points to entry (ii); (ii) reads the study code's `Delta`, and the tool's `Delta` is compared with it so a tool sign defect is a red cell. |
| m3 | adopted | 5, True status | If P-slow qualifies only below an SE ratio of 0.85, that returns to Eric before the run. |
| m4 | adopted | 5, True status | If the drift fallback triggers before Eric answers, Part A does not merge until he has; as a reading, cell 3's counts describe and gate nothing, and the blind-spot sentence stays a rule. |
| m5 | adopted | 5, cell 1 | Scope (the four P-mis cells, the learned plasmode only), per-cell rates in the docs, and the fail branch (plasmode withdrawn from Part A with Eric's agreement, or redesigned). |
| N1 | adopted | 2.3 | Credited to review 14. |
| N2 | adopted | 1, 3 | The exception names the agreement cells; section 3's scope-sentence row carries the SE half. |
| N3 | adopted | 5, pipelines; True status | "Magnitude" and "wholly outside"; the `b` grid is listed. |
