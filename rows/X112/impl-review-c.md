# Review of PR c: `claude/x112-c-shift-policies` (00dbb873)

Diff against `origin/main` (`02e5581b0`): `docs/user-guide/longitudinal.md` only, +170 / -17.
Worktree `/home/user/wt-x112-c`, not edited. Line numbers below are at 00dbb873.

## Verdict: approve with changes

The section is accurate almost everywhere I could check it, the example runs and prints what the
prose says, the move left no dangling reference, and the build and page test pass. One statement
about what the price study covers is wrong in a way a reader would act on (blocking 1), and one
paragraph breaks the six-sentence rule, which the prose tool misses (blocking 2). The rest are
reader-facing improvements.

## What I ran

| check | result |
| --- | --- |
| `sphinx-build -W --keep-going -q -b html docs /tmp/claude-0/x112c-rev -j 8` (from the worktree) | exit 0, no warnings |
| `pytest -q tests/unit/test_documentation_runtime.py -k "user-guide/longitudinal.md"` | 1 passed in 4.4 s; the new fence emits `SparseInfluenceWarning` at n = 200 (Kish 13), not an error |
| `tests/unit/test_documentation_links.py`, `test_documentation_examples.py`, `test_documentation_prose.py` | pass |
| `python -m tests.prose` | no finding on `longitudinal.md` (but see blocking 2) |
| `ruff format --check docs/user-guide/longitudinal.md` | already formatted |
| example at n = 2,000 | `-0.042 (-0.0634, -0.0217) supported`, row `G39.ltmle.tau3`; summary prints `Policy ratio: classifier (default: a policy on a continuous or vector dose)` |
| `Scale(1.1, cap=None)` | `DataError` "... at node 'price_1' the policy 'x1.1' assigns 318 row(s) at risk a dose outside the declared support ..." |
| plain `LogisticRegression` treatment learner | runs, `SparseInfluenceWarning` |
| `variance="policy_weighted", simultaneous=False` on the example | `experimental`, "Row G39.ltmle.tau3 licenses no Wald interval, policy-weighted variance" |
| `outcome="revenue"` without / with `q_bounds=(0, 10)` / with `(0, 5)` | `LongitudinalError` (needs q_bounds) / runs, `supported` (`G39.ltmle.tau3_revenue`) / `ValueError` "observed outcomes fall outside q_bounds" (no clipping) |
| `DynamicRegimen("rr 0.5", (RiskRatioTilt(0.5),) * 2)` on `make_longitudinal`, default method | runs, `experimental` |
| `engaged_t` range, price range | engagement is 0 or 1, prices 4.0 to 10.0, so the bands are [4, 8] or [6, 10] and a cap of 8 never passes a band top |
| `pricing_truth(factors=(1.1,))` | has `up_10` (-0.089), a band-ceiling rise, not the example's cap at 8, so "no truth for this plan" holds |

Claims confirmed against code: `RiskRatioTilt` wording (`interventions/policy.py:798-810`, both
`delta < 1` and `delta > 1`); the cap holds a row at its own dose (`policy.py:337-345`, and
`Scale` alike); the G39-G41 key reads node count, engine, splitting, outcome scale, ratio route
and tuned cap, and not support, atoms or learners (`_support_rows.py:5487-5492`); G39 covers
2, 3, 5 nodes, cross-fitted at 3, revenue at 3 (LTMLE); G39 censored rows at 3 cross-fitted
nodes only; G41 at two nodes; `policy_weighted` licensed on `G39.*.tau2` and `.tau5`, not
`.tau3` (`POLICY_CELLS`, `POLICY_NOTES`, `_support_rows.py:3022-3085`); the study classifier is
the quadratic logistic one (`mtp-pricing.md:56`, Limits row); revenue support [0, 10]
(`datasets/pricing.py:553`); BCa 0.908 to 0.923 on the five-node price cut
(`longitudinal-tmle.md:2822`); `LongPanel` argument meanings (`study.py:2050-2081`); the
density-ratio route table (`scope-and-refusals.md:1039-1048`). Every anchor resolves to a heading
(link test passes).

## Blocking

### 1. Five time points: the default interval is not covered (`:506-508`)

> With the default route, the [price study](...) covers two, three and five time points,
> out-of-fold predictions at three, and revenue at three.

Rows `G39.ltmle.tau5` and `G39.sdr.tau5` carry a Wald shortfall (`SHORTFALLS`,
`_support_rows.py:2712-2731`: "red for the price_down contrast at five nodes and n = 5,000:
coverage 0.9200 ... 0.9230"). `SHORTFALLS` states that "a fit that reads the kind from the row is
experimental", and the roadmap row `mtp-pricing-calibration` says the rows "still label [the
default interval] experimental". A five-period dose fit with the default interval therefore reads
`experimental`; only `variance="policy_weighted"` is licensed there. The sentence, read beside the
last subsection ("licenses the option ... at two and five"), tells the reader the default is
covered at five, which is the opposite of the trade-off. This is a borrowed label fact, so it
must match the owner.

Suggested replacement for `:506-510`:

> The price study learned the ratio with a logistic classifier on squares and products, like the
> example's. With the default route, the [price study](../technical-reference/method-evidence/mtp-pricing.md)
> covers two and three time points, out-of-fold predictions at three, and revenue at three. At
> five time points its default interval ran short on a price cut, covering about 92% of the time,
> so a five-period fit reads `experimental` unless it takes the interval in
> [When few customers carry the interval](#when-few-customers-carry-the-interval). Dropout at
> the dose time points is covered only at three time points with out-of-fold predictions
> ([censored price study](../technical-reference/method-evidence/mtp-pricing-censored.md)).

(Check the paragraph stays at six sentences once the first sentence of `:503-505` is counted;
merge or move the classifier sentence if not.)

### 2. The IPSI paragraph has seven sentences (`:1041-1050`)

The new `RiskRatioTilt` text is appended to the label paragraph: "A fit with ... rows." / "Any
other such fit is labelled `experimental`." / "`IPSI` fits Kennedy's odds tilt." / "The `ipsi`
function ... `RiskRatioTilt(delta)`." / "With `delta` below 1, ..." / "Declare it as a node, ..." /
"[Incremental interventions over time] states the contract." That is seven, and two topics.
`python -m tests.prose` reports none because it does not start a sentence at a backtick or a
bracket. Split after "labelled `experimental`.":

> A fit with a node of three or more levels carries the label of the registered study
> [categorical incremental policies](../technical-reference/method-evidence/categorical-incremental.md)
> when it matches that study's rows. Any other such fit is labelled `experimental`.
>
> `IPSI` fits Kennedy's odds tilt. The `ipsi` function of R's `lmtp` package fits a different
> plan, `RiskRatioTilt(delta)` from `cleverly.interventions`. With `delta` below 1, each treated
> person keeps their treatment with chance `delta` at each time point, and with `delta` above 1,
> each untreated person stays untreated with chance `1 / delta`. Declare it as a node, as in
> `DynamicRegimen("rr 0.5", (RiskRatioTilt(0.5),) * 2)`, and fit it with the default method.
> [Incremental interventions over time](../technical-reference/longitudinal-tmle.md#incremental-interventions-over-time)
> states the contract.

(Adds the import location, which the reader otherwise has to guess.)

## Non-blocking

1. **The reading skips the label (`:448-454`, R5).** The fence prints `supported`, and nothing
   after it says what that means or why it holds. Six sentences, three of which are about dataset
   helpers, sit where the reading goes. Suggested replacement:

   > Raising each month's price by 10%, except where the raised price would pass 8, lowers renewal
   > by about 4 percentage points, with an interval from about 2 to 6 points. `Shift(0.0, cap=None)`
   > changes no price, so the `"current"` plan is the prices customers actually got. The fit reads
   > `supported` because a simulation study checked three-month price plans fitted this way, on one
   > set of folds (`cross_fit=False`); [What the studies cover](#what-the-studies-cover) says what
   > that label checks.

   Then move the `PRICE_BANDS` / `price_rise` / `pricing_truth` sentences to "Other dose plans"
   as one sentence: "To check a fit against a known answer, `price_rise(factor)` builds a rise that
   stops at the top of each band, and `pricing_truth(factors=...)` gives its exact effect;
   `PRICE_BANDS` holds the band." (This also explains `cross_fit=False`, which the reader would
   otherwise change for their own data: `G39.ltmle.tau3` is the in-sample row, and the
   policy-weighted interval needs one fold.)

2. **"The correction step" is used before it is defined (`:469`).** It is its first appearance on
   the page. Library-word replacement: "The fit's correction step, which uses the treatment model
   to remove the bias the outcome model leaves, needs, for each customer and time point, ..."

3. **The overlap condition is implied, not stated (`:458-465`, R7).** The band subsection says
   what the fit refuses but not why a reader should care. Add one clause, from the library-words
   table: "The fit can only learn what customers would do at prices that customers like them
   actually paid, so a raised price must stay inside the band." Also give the engagement values:
   "that month's engagement `e` (0 or 1)", so the reader can check "the cap of 8 never passes the
   top of a band" (bands [4, 8] and [6, 10]).

4. **The label sentence misses two key parts (`:503-505`).** The key also reads the method
   (`LTMLE` or `SDR`) and whether customers drop out, and it does not read the plan itself (the
   study plans are a 12% rise and a 15% cut, the example's is a 10% rise capped at 8). Suggested:
   "The label of a dose plan checks the method, the number of time points, whether the fit uses
   out-of-fold predictions, whether customers drop out, the outcome type, how the ratio is learned
   and whether the cap comes from the data. It does not check your plan, your classifier or your
   band." Also "support label" is on the library-words list and collides with `Support` (the
   band) two lines later; "The label (`supported` or `experimental`)" avoids both.

5. **The moved paragraph now uses terms before the page defines them (`:529-530`, `:539`).** The
   move put "BCa", "Wald interval" and "nominal" ahead of the bootstrap section that introduces
   them (`:576`, `:592`). Suggested: "the bias-corrected bootstrap interval (BCa) covers about 91%
   to 92% of the time, no better than the default interval"; and "close to 95% in large samples".
   The link text "measured here" (`:531`, carried over) names nothing; "([the interval under heavy
   cumulative density ratios](...))" or "([measured on the reference page](...))" reads better.

6. **The `continuous_treatment=` row points at a different form (`:108`).** `LongPanel` takes
   `True` plus `treatment_support=`; the linked section passes `LongitudinalTreatment` a mapping
   of column to band. Suggested cell: "`True` when the treatment column holds a dose at every time
   point. The band goes in `treatment_support=`, where the wide example in [Shift a continuous
   dose over time](#shift-a-continuous-dose-over-time) maps each dose column to its band". And in
   the opening (`:400`): "Name each dose column in `continuous_treatment=`, mapped to the band its
   doses lie in, and ...".

7. **"Five more arguments" (`:104`).** `weights_type=`, `weights_estimated=` and `mechanism_law=`
   also take values (the last is named inside a cell; `weights_estimated=` is deferred to PR f by
   the plan). Write "These arguments take a value instead of a column name." so the count does
   not go stale when PR f adds a row. `outcome_family=`: "`"gaussian"` for a measured outcome or
   `"binomial"` for a yes-or-no one" in place of bare family names.

8. **"The label licenses the option" (`:543`).** "Licenses" is registry vocabulary. Suggested:
   "The option reads `supported` on the price plans at two and five time points. At three time
   points, as in the example above, it reads `experimental`." (The option is also licensed on the
   boundary study's two-node plan, `G10.continuous` / `G24.mtp.in_sample`; "on the price plans"
   keeps the sentence true without listing it.)

9. **Printed interval at full precision (`:445`).** The fence prints
   `(-0.06342293113692325, -0.021695779621732844)`. `tuple(round(x, 3) for x in rise_effect.ci)`
   reads as the prose does.

10. **Unwrapped lines** at `:400`, `:475` and `:1043`, where the rest of the section wraps at
    100. Cosmetic; ruff does not wrap prose.

11. **Optional, outside this file:** `estimands.md` "Modified treatment policies" (around its line
    626, "In a longitudinal fit, a policy is a node of a `DynamicRegimen` plan") could link the new
    user-guide section, so a reader arriving from the point-treatment page finds the worked
    example. Fine to leave for PR g.

## Move and scope

- **No dangling reference or duplicate.** The two inbound links to `#bootstrap-for-sparse-regimens`
  (`survival.md:913`, `results-assessment.md:371`) point at bootstrap content that stayed. The
  bootstrap section keeps a two-sentence pointer (`:584-586`) and its `variance="policy_weighted"`
  table row (`:594`); the moved paragraphs appear once, under "When few customers carry the
  interval". The opening context ("Unlike there, the bootstrap ... does not help") survives, as
  plan-cg-review non-blocking 10 asked. "Price plan" became "price cut", which matches the owner
  (`price_down`).
- **Plan (c) items 1 to 4 are all present:** the H2 with the planned example and all six prose
  topics (band and cap, ratio route, continuous outcome, studies, other forms, tutorial link);
  the move plus the three-node `experimental` fact; the `RiskRatioTilt` sentence (with the
  `delta > 1` half the plan asked to check, worded correctly); the `LongPanel` rows, with
  `weights_estimated=` left to PR f as planned. Review non-blocking 9 (`PRICE_BANDS`,
  `price_rise`, `pricing_truth`) is taken. `SupportBoundary` is not named, which is fine: the
  estimands link covers it.
- **Prose ledger.** No new finding on this page, so no ledger change was needed.

## Reader review of the new section

The guide's persona round needs a fresh reviewer with only the reader view; no subagent tool was
available here, so the round below is my own read against the persona card and quiz, not an
independent round. A fresh persona round should still run before merge (the plan, section 7,
asks for one on PR c, and `progress.md` records none).

- **Mechanical report** (`scripts/render_for_reader_review.py`): no bold openers, no step numbers,
  no dropdowns. The page fails the 2,000-word main-path budget at 8,075 words, which is a
  pre-existing property of this reference-style guide page and not gated for Markdown pages; the
  new section adds about 1,025 prose words. Tables: the new five-row `LongPanel` table compares
  arguments across the same column, so it qualifies.
- **Paragraphs:** every paragraph of the new section is at most six sentences (counted by hand);
  only the IPSI paragraph fails (blocking 2). No em dash, no boilerplate opener, no page
  narration. "X, not Y" appears twice ("not the range the sample shows", "not where it would pass
  8"); both are the point of their sentence.
- **Persona flags:** blocking-class: "correction step" undefined (NB 2); the output's label has no
  reading (NB 1); `cross_fit=False` has no reason, so a reader would change it on their own data
  and lose the label (NB 1); BCa and Wald appear before their definitions (NB 5). Minor: "support
  label" beside `Support` (NB 4); "licenses" (NB 8).
- **Quiz (section-level):** Q1 (effect on renewal of a 10% monthly rise capped at 8, against
  current prices, `:399`, `:448`) and Q2 (about 4 points lower, interval 2 to 6, `:448`) are
  answerable. Q4 is only half answerable: the refusal outside the band is stated, the overlap
  reason is not (NB 3). Q5 is answerable (band function, columns, cap, classifier). Q6 is
  answerable from `:503-505` (the label does not check your classifier or band), and is wrong at
  five time points until blocking 1 is fixed. Q7 ("why cap the rise at 8?") is answered at
  `:460-463`.
- **Headings** predict their content; "How the fit weighs each customer" and "When few customers
  carry the interval" are plain landmarks.
