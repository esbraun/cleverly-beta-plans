# Accuracy review, round 3: X107 part (b), quickstart

Scope: `git diff HEAD~1 -- docs/getting-started/` at x107-b `bd952db17` ("Fix reader-review round 2
findings in the quickstart"). Line numbers are those of `quickstart.md` at that commit. Round 2:
`accuracy-review-2.md` in this folder.

**Verdict: fix then merge.** The new DR-TMLE sentence drops the qualifier its owner page puts on
it, and the owner page names a case where the claim is false. Every round-2 major and minor is
fixed or fixed in substance. Every specific new number checks out.

Counts: blocker 0, major 1, minor 3, nit 6.

## What I ran

- The page's study, fit, `assess()`, benchmark and `omitted_confounding` calls on
  `make_linear_ate(n=2_000, seed=7)`, plus probes: SD of `Y`, `result.to_frame()` (all columns),
  `effect.available_methods()`, the million-row population SDs, a cross-fitted fit without
  `q_bounds`, and `result.diagnostics.score_equations()`. Output:
  `/tmp/claude-0/x107-acc-b3/out.txt`.
- `pytest -q tests/unit/test_documentation_links.py -k quickstart`: 3 passed.
- `pytest -q tests/unit/test_documentation_runtime.py::test_every_nonsemantic_example_runs -k
  quickstart`: 1 passed.
- Read against: `docs/technical-reference/dr-tmle/index.md` and `dr-tmle/theorem.md` (case
  table), `validation-methods.md` (line 822, benchmark table at 1235-1236, E-value at 2434),
  `cv-tmle.md#fold-and-outcome-scale-rules`, `user-guide/results-assessment.md#read-the-support-label`,
  `src/cleverly/study.py` (`identify`).

## Round-2 findings

| round 2 | status | evidence |
| --- | --- | --- |
| 1 (major) TMLE weighting | fixed | line 150-151 "giving more weight to patients who got the option that was unlikely for patients like them"; consistent with the probability-limits sentence at 173-175 |
| 2 (minor) bias-removal condition | fixed in substance | line 151-152 adds "When the treatment model is close to right"; "most of" was dropped (nit 1) |
| 3 (minor) offer-side strength vs `cf_d` | partly fixed | the denominator problem is gone ("that only the confounder would add"), but the quantity is now "the share of the ... weights", not of their average square (minor 2) |
| 4 (minor) DR-TMLE narrowing | over-corrected | "only when known" is gone, but the added clause is now universal and false in one case (major 1) |
| 5-9 (nits) | 6 fixed by the restructure (line 313-316 ties the 360 count to leaving out the learners); 5, 7, 8 open and optional | |
| 10 (nit) key section names | out of this diff | key.md also still carries the round-2 ledger row (nit 6) |

## Findings

### 1. (major) "The ordinary TMLE interval holds wherever DR-TMLE's does" is false without its qualifier

Line 348-349: "the package establishes this only in some cases, such as known treatment
probabilities, and the ordinary TMLE interval holds wherever DR-TMLE's does".

What is wrong: the owning page limits the claim: "In every case that an analyst can name before a
fit, the ordinary TMLE interval is valid or conservative whenever the DR-TMLE interval is"
(`dr-tmle/index.md` line 95-97). The theorem page names the exception: "`g_n = φ_n(g_0)`, with
`φ_n` tending to the identity, is a one-wrong case where the DR-TMLE interval holds and the plain
TMLE interval does not" (`dr-tmle/theorem.md`, just above the case table; the case-table row
"`Q̄` wrong, `g_n = φ_n(g_0)` ... or H1" reads "valid under the remaining rates"). Such cases
cannot be recognised from a fit, which is why the owner's qualifier exists. The first clause
("establishes this only in some cases, such as known treatment probabilities") is accurate.

Fix: "...; the package establishes this only in some cases, such as known treatment probabilities,
and in every case you can name before fitting, the ordinary TMLE interval also holds
([DR-TMLE](...))." Update the key.md ledger row to match.

### 2. (minor) The offer-side strength is a share of the weights, not of their average square

Line 225-226: "On the offer side, it is the share of the adjustment step's weights (one over each
patient's predicted chance of the option they got) that only the confounder would add."

What is wrong: `cf_d` is the confounder's share of the representer's second moment
(`validation-methods.md` line 822; `gain_d = ν²/ν²_short − 1`, line 1236). The printed note says
"cf_d the share of the average squared weight that only they would add", and the benchmark table
prints the row "average squared weight 4.112 / 4.031". A share of the weights themselves is a
different (and undefined) quantity. The parenthetical gloss of the weight is right: 4.112 matches
the mean of one over the squared offer chance of the option received, with chances 0.27 to 0.77.

Fix: "it is the share of the average squared weight in the adjustment step (each weight is one
over the patient's predicted chance of the option they got) that only the confounder would add."
Also rewrap line 226, which runs past 160 characters (nit 5).

### 3. (minor) The consistency example says two forms of the offer "would break it" unconditionally

Line 69: "every offer means the same thing ... A phone call for some patients and a home visit for
others would break it".

What is wrong: consistency fails only when the versions of the offer have different effects. The
package's own Conditions text says "every way of getting the same level has the same effect"
(printed by `effect.summary()`). A phone call and a home visit that work equally well do not break
it. "every offer means the same thing" is stricter than the condition but harmless; the example
is the part a reader will apply.

Fix: "A phone call for some patients and a home visit for others would break it if the two work
differently."

### 4. (minor) The limits paragraph drops "no study covers this unbounded score" from the main path

Line 277-279: "One simulated sample also cannot show that the interval covers the truth 95% of the
time; the package's evidence for that comes from its simulation studies, listed in the last
Details block above."

What is wrong: read alone, the sentence says the studies give evidence of 95% coverage for this
fit. The study behind the `supported` label uses an outcome with a bounded range and a varying
effect, and no registered study covers this unbounded law. The round-2 page said so on the main
path (the before-page ledger row "No study covers this unbounded law" was kept there); the
condition now survives only in the dropdown table (line 259, "The study's outcome has a bounded
range"). The writing guide keeps a claim's condition in the sentence.

Fix: "...; the package's evidence comes from simulation studies of similar fits, listed in the last
Details block above, and none of them uses an unbounded score like this one."

### Nits

1. Line 151-152: "the adjustment removes the bias" overstates slightly; with the treatment model
   only close to right, a second-order remainder (the product of the two models' errors) stays.
   "removes most of the bias" (round-2 wording) is exact.
2. Line 214: "built to make one equation hold". `result.diagnostics.score_equations()` prints
   "Equations: 2" (outcome means and ate), and the assessment row says "every estimating
   equation". "built to make its estimating equations hold" matches the printed output. The ATE's
   single efficient influence-curve equation is defensible in theory, so this is a nit.
3. Line 245: "The E-value row asks the same question as a risk ratio": the preceding sentence is
   about the benchmark bound, a different question. "The E-value row asks how far the estimate is
   from zero on a risk-ratio scale: ..." or simply drop "the same question as".
4. Line 322-323: "report the interval with more caution" is vague. Optional, more exact: "if either
   model, the treatment model especially, looks wrong, the interval may not hold."
5. Line 226 is one source line of about 190 characters; rewrap.
6. `key.md` line 67 still reads "DR-TMLE claim | corrected: shown only with known treatment
   probabilities"; update with finding 1. Round-2 nits 5 ("slow"), 7 (benchmark range is for the
   point estimate) and 8 ("push the other way") remain open and optional.

## New claims checked with no finding

- "1.5 points is about 0.8 standard deviations of the score": SD of `Y` at `n=2_000, seed=7` is
  1.905, so 1.5/1.905 = 0.787. The million-row population SD is 1.924 (0.78); within-arm SD 1.745
  (0.86). "about 0.8" holds on every reading.
- "could shift the estimate by at most about 0.28 in either direction, so the range stays well
  above zero": `omitted_confounding` prints "Largest shift: 0.276", range [1.237, 1.788] around
  1.513, alignment 1.000 (worst case), "range excludes 0". The dropdown's 1.237 to 1.788 matches.
- "Leaving out `discharge_risk` would move the estimate from 1.51 to 1.78"; 0.870 (cf_y), 0.020
  (cf_d): benchmark summary 1.513 to 1.775.
- Score-side strength ("the share of the score's variation left after adjustment that the
  confounder would explain") matches `cf_y` (line 822 and the printed note).
- E-value: "how strongly a missing confounder would have to be tied to both the offer and the
  score to explain the effect away ... about 3.5, after the package converts the score's effect to
  an approximate risk ratio": assessment row 3.52 / 3.34; equal-strength threshold per
  `validation-methods.md#e-value`.
- `identify` description: `PointIdentification.identify` binds the estimand to a functional and
  returns assumptions and method availability; it raises `CapabilityError` for an unsupported
  composition and `DataError` for a value the data lack. No learner is fitted. "checks that the
  question fits the data's columns and roles ... It fits no model" is accurate.
- "The Methods table lists TMLE and three related estimators": tmle, adaptive_iptw,
  collaborative_tmle, drtmle; "8 do not".
- Interval note: summary note [1] "widened on the side where a skewed outcome makes misses more
  likely"; sides 0.0905 each, so centred. Dropping `interval_scale` from the printed columns
  orphans no later reference.
- Support label: "`experimental` means they do not, or a condition the summary's notes name
  applies" matches `results-assessment.md` (an `experimental` note "says in plain words why").
- "On your own data": the cross-fitted fit without `q_bounds` raises `CapabilityError` naming the
  held-out-rows scale and "no shipped result covers that scale", and advises "fit in sample with
  cross_fit=False" without a known support; matches `cv-tmle.md` ("The audit found no reviewed
  result for a scale taken from the observed sample") and the page's "No published result covers
  that, so it refuses the fit".
- In-sample advice for an outcome with no statable range: "no cross-fitted route" matches the
  refusal; "the interval of an in-sample fit is valid only for such models" is a necessary-condition
  simplification of the Donsker condition stated in "Why TMLE with these settings" (accepted in
  round 2). The assessment does print an "outcome and treatment models" row to consult.
- Code comment "Only simulated data has a known truth; drop this line on your own data" and the
  `PointTreatment` column-name comment: accurate.
- `index.md`: only "public" removed; the input-format list is unchanged.
