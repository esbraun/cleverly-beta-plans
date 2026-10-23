# X88 sequential-offers: accuracy review 4

Reviewer: accuracy reviewer (read-only). Rewrite: branch `claude/project-thread-6y4xsw`, commit
49809d2, reviewed against 1bb33a3. Inputs: the source diff (compared paragraph by paragraph), the p4
reader's view and mechanical report, `key.md`, `src/cleverly/_support_rows.py` (G01),
`src/cleverly/datasets/offers.py` (`OFFER_PLANS`), and the refute report text.

Outputs: no stored output changed apart from the run timestamp, and every output appears verbatim in
the p4 reader's view. The callback is unchanged. I ran the notebook's five fast documentation tests
(`pytest tests/unit/test_documentation_runtime.py -k "sequential and offers"`, which includes
semantics and narrated decimals): 5 passed. No statistical content changed. Main-path words are
2,597 of 2,600.

## Part A: the key

No change: Q1 to Q7 stand as approved in accuracy-2 and accuracy-3. One ledger update:

- **Approved:** the drop of the data-reading sentence "Win-back then ship is best (0.6268) and a
  weekly discount worst (0.4596)". The printed truth table shows both levels. No later prose relies
  on the ranking of the true levels, and the callback still checks 0.6268 against the generator.
  Ledger fate: "dropped from prose: the printed `ey_regimen` rows show the levels and their order".
- **Approved:** the drop of the `offers_protocol()` narration in protocol-heading. The code line and
  its comment say the same.
- **Ledger update needed:** the validation-heading row ("none checks an identification assumption",
  fate "simplified: assessment-heading") no longer holds (finding 3).

## Part B: findings

### Round-3 findings: status

| accuracy-3 finding | status |
| --- | --- |
| 1 seed clause | fixed: "so the draw was not picked for its results" restored |
| 2 future-treatment gloss | fixed: "a measurement taken before it" |
| 3 plasmode gloss | fixed: "data simulated to mimic these" |

### Round-4 changes checked and accurate

- association-reading: each number is tied to its arrow correctly. The offer changes engagement
  (0.886 against 0.551). Engagement drives the offer: "no offer to 0.399 of engaged customers and
  0.308 of the others" is the crosstab normalised by engagement row. Engagement drives staying
  tracked (0.969 against 0.929). "puts both engagement-based policies too low" also holds:
  0.049 against 0.072 and 0.050 against 0.099.
- At a glance: "about 9 fewer in 100" (0.088) and the gloss of win-back then ship ("free shipping
  for engaged customers instead of nothing") match `win_back_then_ship`.
- ltmle-reading: the nearest row `G01` is the canonical LTMLE row with a two-level treatment
  (`long_row` default `treatment=_TWO`) and no qualifiers. "differs in the treatment (here three
  offer levels) and in the logged probabilities" is therefore the printed "differing on treatment,
  qualifiers" in plain words.
- Own-data comments: association (`OFFER_PLANS` is a dict from name to a function of a 0/1 array;
  the fixed policies are `_always(...)`, which return one offer for everyone) and identify
  (`OFFER_WEEKS`, `plans` entries as a tuple or `rule(name, f)`). Both match the code.
- Calibration gloss: a slope of 1 means "neither too spread out nor too bunched". That is right: a
  slope below 1 means predictions too extreme, and above 1 too compressed.
- Noise row: "about a hundredth of a standard error" matches the printed paired shift of -0.0125
  standard errors.
- interpret: "hidden-cause, declared-code, or no-spillover assumptions" names the same three as
  before.
- plan: dropping "The method below fits one model per week instead" loses nothing, because
  ltmle-heading describes the week-by-week models.

### Minor

**1. refutation-reading: the bootstrap comparison is fair in kind but stated too confidently.**

Quoted: "the bootstrap refits spread by 0.0160, a little less than the standard error, so neither
looks like a warning."

The comparison itself is fair. With cross-fitting off, each bootstrap refit repeats the whole fit
on a resample of customers, so the spread of the refits estimates the estimate's sampling standard
deviation. The influence-curve standard error, 0.0204, estimates the same thing. The probe also
puts the true sampling spread near the standard error (main LTMLE SE/SD ratios 0.97 to 1.05,
summary.log).

Two parts overstate it:

- **"a little less".** 0.0160 is 78% of 0.0204, about a fifth lower.
- **Precision of the spread.** A standard deviation from 20 refits has a relative standard error of
  about 1/√(2·19) ≈ 16%. The gap is therefore about 1.3 of those standard errors, which is
  consistent with chance but not evidence of agreement.

The library's own report also warns that the spread need not match the standard error. Its
bootstrap text says "the spread tends to exceed the standard error" under copy-fold resampling, and
names the subset test as "the calibrated stability check". The subset row already makes the
standard-error comparison properly (rho 0.93).

Suggested fix: "the bootstrap refits spread by 0.0160, about four fifths of the standard error,
which 20 refits cannot tell apart from it; neither looks like a warning." Or drop the
standard-error comparison for the bootstrap and let the subset row carry it.

**2. At a glance: the sign mismatch from round 1 (finding 11) is back.**

Quoted: "A discount every week lowers it by 0.088, about 9 fewer in 100 (interval -0.147 to
-0.029)".

What is wrong: "lowers it by" takes a positive size, but the interval is quoted for the signed
change. A reader can take it as "lowers by between -0.147 and -0.029", a rise. Suggested fix:
"lowers it by 0.088, about 9 fewer in 100 (interval 0.029 to 0.147 lower)". Or keep the signed
form: "changes it by -0.088 (-0.147 to -0.029), about 9 fewer in 100".

**3. assessment-heading: the caveat that these checks cannot test the key assumption was dropped.**

Quoted (removed): "None of these can test whether an unrecorded cause drives consent loss."

What is wrong: the heading is "Check the weights and the consent model". Without the sentence, a
reader can take a clean assessment as support for the consent assumption. assessment-reading says
only that the diagnostics "cannot show [the consent model] is right", which is about the model, not
the hidden cause. refutation-heading and interpret do keep the point, so nothing false is said, but
the ledger row for this claim no longer holds. Restore a short clause (for example "...and how well
the consent model predicts, none of which can test for a hidden cause of withdrawal"), or record
the drop and its reason in the ledger.

**4. refutation-reading Details: hedges moved into a dropdown whose title does not name them.**

The main path keeps the condition in plain words ("these readings are judgments"), so this is not
a main-path explanation hidden to meet the budget. But the specific hedges now sit under "Details:
checks that cannot run on this fit", which a reader looking for them would not open: no study sets
the threshold of 2, and the refutation study covers LTMLE only on time-to-event outcomes. Main-path
words are 2,597 of 2,600, so the move looks budget-driven. Retitle the dropdown to something like
"Details: what backs these readings, and checks that cannot run".

## Part C: quiz grading (persona 4)

| question | grade | notes |
| --- | --- | --- |
| Q1 | partial | Names the five plans and the week-4 full-price share against no offers. Leaves out the population and "had everyone stayed tracked". The persona did give that condition in Q2, so it read it but did not treat it as part of the question. "Which beats which" is also missing. Three of four personas have left out the population. |
| Q2 | partial | Every number is right, including the signed discount interval (-14.7 to -2.9 points), and "if everyone stayed tracked" is now included. Leaves out "sampling variation only" and the correct-consent-model condition. This is the third persona in a row to drop it from the manager answer. |
| Q3 | correct | All three mechanisms, with 0.646 vs 0.562 and 0.049 vs 0.072. |
| Q4 | correct | All five conditions, what covers the offer parts, the three uncheckable ones, and the status of the consent model. |
| Q5 | correct | Every cell in the key plus association, `OFFER_WEEKS`, and `plans`. |
| Q6 | correct | No best of the three, one simulated sample, not a bound, a pilot that agrees is not proof, sampling variation only. |
| Q7 | correct | Full answer. |

Summary: 5 correct, 2 partial, 0 wrong. The two page signals persist. The population is absent from
At a glance (Q1). The interval condition sits in the caveat paragraph rather than beside the
numbers readers quote (Q2).
