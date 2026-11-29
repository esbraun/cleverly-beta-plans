# X11 (n2) registration review: learned-rule-ovb-limits

Reviewer: fresh narrow reviewer. Worktree `/home/user/cleverly-tmle-n2s`, branch
`claude/x11-n2-study`, head `d7482738a`. Scope: the non-merge commits after `80da1a41` that belong to
this row: `74d1047e7` (register, rows, docs), `d7482738a` (clause bindings) and `981fe5d68` (tutorial
limits pinned descriptive). The memory-guard commits `82a279da8`, `559826fbf`, `541f412c6`,
`37cb25adb`, `9425defd1` and `32f6c9dd9` arrive through the main merge `a3be22ec8`. They are X106
work and I did not review them. I also reviewed the read-only `exact-endpoint-diagnosis.md`.

## What I ran

- `pytest tests/unit/test_learned_rule_ovb_limits_registry.py tests/unit/test_learned_rule_ovb_limits_design.py`: 134 passed.
- `pytest tests/unit/test_method_evidence.py -k "ovb-limits or ovb_limits or binding or grid or registry or reason"`: 1835 passed, 192 skipped.
- `pytest tests/unit/test_documentation_prose.py tests/unit/test_documentation_links.py tests/unit/test_study_provenance.py`: 5930 passed.
- `pytest tests/canonical/property_differential.py -k "learned-rule-ovb-limits and (binding_witness or stated_reason or own_binding or unperturbed)"`: timed out at 1,700 s with no result (see the end).
- Probes on fresh fits (scratchpad `rev2/probe.py`, `rev2/probe2.py`). Mutations of `_lr_rows` on an
  archived copy of HEAD (`rev2/m1.py` to `m6.py`, `rev2/run_mut2.sh`). The worktree was not touched.
- I recomputed the diagnosis and the page numbers from the committed parquet and csv files.

## Findings

### M1 (major): the rows license compositions that no cell measured, and the page says they do not

`src/cleverly/validation/_interpretation.py:1746-1789` (`_lr_rows`). The scope sees only the
axes `fit_configuration` records (`_interpretation.py:300-337`): the outcome, treatment and
missingness fingerprints, folds, n, events, arms, and the known-mechanism flag. `bound_features`
(`src/cleverly/sensitivity/omitted_variable.py:1691-1738`) adds no feature for weights, a rule-learner
loss, fold targeting, or the intermediate learner. The estimate cap passes each of these, because the
estimate reads `supported` on each of them. On a fresh S1-law draw at n = 2,000 (seed 123457, fold
seed 98765), with the study's learners and `n_folds=10`, every one of these fits prints
`limit_reading.licensed == True` with the `learned_rule` row's sentence:

| fit | estimate | limits |
| --- | --- | --- |
| `weights="w"`, w ~ U(0.5, 1.5) | supported | licensed |
| `LearnedRule(loss="blip", learner=LinearRegression())` | supported | licensed |
| `targeting_scheme="fold"` | supported | licensed |
| `repeats=2` (the split-mean row) | supported | licensed, with the sentence "the mean over five splits (repeats=5)" |
| `cf_y = cf_d = 0.9` | supported | licensed |
| S5 law, `intermediate_learner=RandomForestClassifier(...)`, level z = 1 | supported | licensed. The fingerprint omits the intermediate learner (`_interpretation.py:300-303`) |

Concrete failure scenario: the support row `T39.blip` (`src/cleverly/_support_rows.py:805-830`)
records the blip rule learner's own interval at n = 2,000 with an SE about 3.5% small and coverage
0.9375. The `learned_rule` row then prints "The 95% limits of this bound covered at the nominal level
on the fold-evaluated value of a rule learned in each of 10 folds" on that fit, and S1 used only the
plug-in `LearnedRule()`. The S5 row divides by q(z | A, W), and the `level_mask` control shows that this
term matters (6 to 8 level SDs). Yet any q learner reads licensed.

Law and strength are unkeyed in the shipped X82 rows too (`ovb-limit-coverage.md:198` discloses that).
That part is precedent. The new page, though, states the opposite of the code.
`docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:408` says that "another
learner, law or fold count prints the descriptive sentence". A different law prints licensed, and so
do a different rule learner and a different intermediate learner. Three more pages carry the same
claim:
- `docs/user-guide/learned-rules.md:289-292`: "A simulation study covers them on the fits it measured ... Any other fit prints them as descriptive".
- `docs/roadmap.md:1099`: "licenses them at its laws".
- `docs/technical-reference/validation-methods.md:1436-1446`: it lists the axes as if they were complete.

Fix: key what the evidence lacks. The intermediate learner can enter the fingerprint when the data
has an intermediate. A rule-learner loss can enter as a bound feature or qualifier, which the support
rows already key (`rule_learner_<loss>`). For weights and fold targeting, either key them or state
them as an unmeasured but licensed limitation. The validation-methods table says the theory admits
them ("none changes the functional"), so a disclosure is defensible. Correct the four sentences
above, so that the Limitations table names every unkeyed axis: law, strength, weights, fold targeting,
repeat count, and the covariate count above n = 2,000.

### M2 (major): the registry test's mutation controls do not catch most over-broad rows

`tests/unit/test_learned_rule_ovb_limits_registry.py:169-238`. The controls cover n, the outcome
learner and the fold count only (`:196-213`). I widened `_lr_rows` one axis at a time and ran this
file together with `tests/unit/test_omitted_variable_part_g.py`. I also ran the event-floor and
known-mechanism mutations against `test_refutation_gate.py`, `test_check_summaries.py`,
`test_sensitivity_limit_coverage_registry.py`, `test_evalue_part_g.py` and
`test_learned_rule_bound_limits.py`.

| mutation | result |
| --- | --- |
| `learned_rule` row event floor 390 changed to `None` (any event count) | passes, 100 of 100. The floor test (`:169-179`) parametrizes only rows whose floor is set, so the row drops out silently |
| `known_mechanism={known, False}`, so the optimal row also covers an estimated g | passes |
| `arms={2, 3}` | passes |
| `covariates_per_row_max=None` | passes |
| `estimand_kinds=None` | passes |
| `learners=None` | fails (8 rows), as intended |

For item 1(b): the optimal row is correctly limited. `scope.mismatch` on a fresh S9 fit returns
`known mechanism False`, on S10 `cross-fitting 'off'`, and on S8 `arm count 3`. Nothing pins this,
though. `test_a_reporting_cell_prints_unlicensed_limits` (`:231-238`) passes through the estimate cap,
because S8, S9 and S10 read experimental. It would still pass if the optimal row covered an
estimated g, and it would start failing only once that estimate became supported.

Fix:
- Assert that every binomial row has a floor (`min_event_count_min is not None`).
- Add a mismatch control for each axis: `min_event_count = floor - 1`, flipped `known_mechanism`, `arms=3`, a foreign estimand kind, and a covariate ratio above the cap.
- In the reporting test, assert `row.scope.mismatch(fit_configuration(...))` for S8, S9 and S10 against the row their features name, independent of the cap. This is plan 4.6's "an unmeasured configuration prints the registry's unlicensed label".

### m1 (minor): the split-mean row's sentence names repeats=5 on a fit at another repeat count

`src/cleverly/validation/_interpretation.py:1675-1684` and `:1771-1776`. The configuration
records no split count. `FitConfiguration.replicates` is the refuter's R, so no scope can restrict
it. A `repeats=2` fit prints the sentence "the mean over five splits (repeats=5) ... Another law,
learner or fold count is not covered". On over-licensing: the study ran R = 5 only. The point row
`T38.split_mean` (`_support_rows.py:778-780`) already licenses the estimate at any fixed R on the
linearity argument and says so. The limit's variance rule (2.5 of the plan) is the same one-draw
combination at every R, so I judge this an acceptable licence. It is disclosed at
`learned-rule-ovb-limits.md:410` and in the grid. The printed sentence still misleads, though.
Scenario: a user at `repeats=2` reads a licence that names five splits. Fix: end this row's sentence
with "Another repeat count reads licensed on the linearity argument and was not measured", as T38
does.

### m2 (minor): the page states S10's split as measured

`docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:346-350`. The narration
attributes the shortfall to "S10: the in-sample fit's optimism". The committed columns identify only
S10's total inward bias (+0.170 SD). The point-versus-scale split is inferred from a match with
learned-rule-optimal-compositions' +0.179 and from S9's +0.015 (diagnosis "S10 (total identified;
split inferred)"). S7's regret split is measured. Scenario: a reader cites the page as evidence that
S10's majorant and in-sample scale are unbiased. Fix: "S10: an inward bias of 0.17 SD that matches
the in-sample fit's published optimism; the committed columns do not split it into point and scale".
The rest of the narration checks out against the parquet:
- S7 upper's declared and exact coverage are both 0.9612 or 0.9613 (3,845 of 4,000).
- S10 lower's are 0.9637 or 0.9638.
- `__exact` equals `__declared` in truth, limit and `limit_covers` on every draw of both rows.
- The SE ratios are 0.978 and 1.011, and the identity-limit coverages 0.9685 and 0.9655.
- The mean k values are 1.874 and 1.933, at centres 0.770 and 0.399.
- Most exact rows read 0.973 to 0.990.

### m3 (minor): the diagnosis's "no cushion" argument is not specific to the two rows

`/home/user/cleverly-beta-plans/rows/X11/exact-endpoint-diagnosis.md`, Verdict, second bullet.
The diagnosis says that "the other learned-rule rows' exact endpoints lie inward of their targets
... These two have no such cushion". In the parquet, S4_s0 has `fold_norm_gap` 0 on every draw, and
its exact truth equals the declared truth (exact coverage 0.9795 equals declared). S4_s2's truths
differ by at most 2.5e-4, and its exact coverage is 0.9730, equal to declared. Those rows also have
no cushion. They clear 0.96 because their declared one-sided coverage is higher. So "the exact
endpoint is the declared target" explains why exact coverage equals declared coverage. It does not
explain why these two rows fall below 0.96: the bias and range-logit decomposition does that. The
diagnosis's conclusion stands, because the decomposition carries it. Scenario: a later reader
treats "exact = declared" as a red flag and withholds S4_s0 or S4_s2. Fix: name S4_s0 and S4_s2 as
the other zero-gap rows.

The rest of the diagnosis reproduces from the committed files:
- The S7 algebra recovers θ̂, σ̂ν̂_sup and σ̂ν̂̄ per draw from the shared draws of the three S7 rows, and the rebuilt lower end matches to 4e-16.
- The normal-model figures are 0.9656 and 0.9650.
- S7 lower reads -0.040 and S9 lower +0.015.
- learned-rule-optimal-compositions publishes the regret 0.0012 to 0.0028 (`learned-rule-optimal-compositions.md:176`) and the in-sample lean +0.179 (`:199`).

The reasoning is sound. One nit on the comparison: the compositions in-sample fit had a known g, and
S10 estimates g. The diagnosis says "there also on RM30 at n = 2,000" without noting the difference.

### m4 (minor): the grid headline describes the gated and reporting cells with the primary summary's numbers

`docs/technical-reference/method-evidence/validation-grid.md:192`. The row reads "4,000 replications
x n=2,000 on seven gated cells and three reporting cells; worst standardized bias 0.0540, lowest
coverage 0.9455". Those two numbers come from `summary.csv`. That file holds the 22 primary rows of
S1 to S4, S6 and S7, with no S5 and no reporting cell. Among the property-phase positives, S7
optimal_upper reads standardized bias -0.098 and coverage 0.9407. Scenario: a statistician takes
0.054 as the worst bias of the gated ends. The test (`test_method_evidence.py:3250-3253`) ties the
numbers to the summary, so change the wording instead. For example: "primary phase on six gated
cells: worst standardized bias 0.0540, lowest coverage 0.9455".

### m5 (minor): the event floor is described as an event count

`docs/technical-reference/validation-methods.md:1443` says "A binary outcome also needs at least
390 events". The axis is the smallest count of events or of non-events in either arm
(`_interpretation.py` `event_count`). The paragraph also omits the covariate-ratio cap
(`covariates_per_row_max`, 0.001 or 0.0015). Scenario: a fit with 1,500 events and 300 non-events
in one arm reads as covered and prints descriptive. Fix: "at least 390 outcomes of each kind in each
arm, as the tutorial puts it".

### n1 (nit): stale future tense on S5's sentence

`docs/technical-reference/method-evidence/learned-rule-ovb-limits.md:81` says "its registry sentence
will name the property phase, its refusal rate and its conditional coverage". The row is now
registered. Its sentence (`_interpretation.py:1714-1716`) names the refusal rate (about 5%, against
209 of 4,000 measured) and the conditional coverage, but not the property phase. Either reword in the
past tense or drop "the property phase".

### n2 (nit): S5's two-sided coverage near the cutoff

`learned-rule-ovb-limits.md:339-340` says "two-sided coverage reads 0.933". The lower end reads
0.9333 and the upper 0.9345. Write "0.933 to 0.935", as the one-sided pair already is.

### n3 (nit): the tutorial's stated reason is true but not the only one

`docs/examples/treatment-rules.ipynb` (the rule-bound Details dropdown) says that the study measured
fits with more outcomes of each kind per arm. The tutorial's smallest count is 294, below 390, so this
is true. Its outcome learner's fingerprint (a `make_pipeline` step name, no `tol=1e-10`) also differs
from `_LR_OUTCOME`, so the fit would stay descriptive at any event count. No change is needed unless
the page is meant to tell a reader how to get licensed limits.

## Items checked and found sound

1. **Rows against evidence (item 1).** Each row's estimand kinds, outcome family, learners
   (fingerprints match the declared fits), folds (10, or 5 for S4), `n_min=2000`, arms {2}, nodes
   {None}, influence-curve inference and the known flag match its cells. The registry test
   confirms them against a declared fit of every cell. The event floors lie between the minimum
   and the 5th percentile of the property draws, as the docstring states:
   - S1: 390 against 363 / 396.
   - S2: 390 against 357 / 397.
   - S3: 390 against 371 / 397.
   - S6: 390 against 356 / 397.
   - S7: 390 against 361 / 397.
   - S5: 420 against 398 / 434.

   `event_count(result.data)` equals the whole-frame count on S5's level results and on S6 and S7,
   so the floor is read on the same quantity the test computes. Every named cell passed in
   `properties.csv`. The reporting cells S8 to S10 add no row. The breadth problems are M1 and m1.
2. **Seed test (item 3).** `tests/unit/test_learned_rule_ovb_limits_design.py:1216-1225`. Once the
   study is registered, its own record carries `SEED` and `RESAMPLING_SEED`, so the old assertion
   would fail on itself. The edit excludes exactly that one record and asserts
   `len(others) == len(registered()) - 1`, so a second record with this slug would still fail. Over
   all 178 registered records, the only one carrying 20891284 or 20891285 is this study's own. The
   edit is legitimate and hides no collision.
3. **Clause bindings and the reason (item 4).** The seven witnesses in
   `tests/canonical/clause-bindings.csv` (`d7482738a`) come from the binding search: the search log
   reads "7 of 8 clauses bound". The `test_method_evidence` binding and reason tests pass. The
   eighth clause, `refusal rate below bound`, carries `unperturbed input:
   tests.unit.test_learned_rule_ovb_limits_design:refusal_witness_rows`. The study design
   introduced that reason before the run (`docs/development/method-benchmarking.md:264`, with this
   clause as its stated case). Its two conditions are tested in the design file:
   - No kind moves the clause (`test_no_perturbation_moves_the_refusal_clause`).
   - The witness frames decide both ways (`test_the_refusal_clause_is_bound_by_its_witness_rows`), with a mutation control.

   The CI job's `unperturbed_input` check verifies it against the committed rows. Nothing here
   loosens a gate or invents a witness.
4. **The `BIAS_GATED` and `DIAGNOSTIC_PROPERTIES` additions** (`tests/studies/evidence/document.py`,
   `tests/unit/test_method_evidence.py`) match the families' roles in `properties.csv`. The new
   `measured()` branch renders the diagnostic families' one-sided coverage.
5. **Docs numbers (item 6).** These match `summary.csv` and `properties.csv`:
   - The grid's 22/22 and 82/82 (26 positives, 26 inflated-SE controls and 15 pairs, or 30 cells).
   - The seven Limitations rows.
   - S5's 3,791 and 3,992 reporting fits, its 870 draws in the (2, 3] bin and one-sided 0.954 to 0.956.
   - The exact-endpoint values.
   - The fold-norm gap rows.

   The stacked page's row and the README status are accurate apart from the breadth wording in M1.

Binding check (`tests/canonical/property_differential.py`, the learned-rule-ovb-limits witness,
reason and own-binding cases): not completed locally. The selection hit my 1,700 s timeout (exit 143) with no result, so this review does not confirm the seven witnesses or the reason. The CI `property-differential` job is the check of record

Verdict: needs fixes

## Remediation

| item | fix | evidence |
| --- | --- | --- |
| M1 | Narrowed the rows. `FitConfiguration` gains `rule_learner`, `intermediate_learner`, `weighted`, `targeting` and `strength`; `CalibrationScope` gains `rule_learners`, `intermediate_learners`, `weighted`, `targeting_schemes` and `strength_max`, unrestricted on every other row. The eight rows key the plug-in rule, the S5 intermediate learner (no intermediate elsewhere), unweighted rows, pooled targeting and a multiplier at most 0.274 (cf_y 0.3, cf_d 0.2). The bound passes its strength, and the robustness value the strength at its confidence-limit value. A weaker strength stays licensed: the zero-strength limits are the estimate's interval (the existing witness in `test_learned_rule_bound_limits.py`), which the cap licenses only when `supported`. Unkeyed with a stated reason on the page: the law (as the X82 rows), the split count (m1), and n above 2,000. The four passages (page Limitations and registry paragraph, user guide, roadmap, validation-methods) now state the keyed axes and the unkeyed ones | the review's probes as fresh-fit tests: blip learner, fold targeting, weights and a forest intermediate learner print descriptive, cf 0.9 descriptive, cf 0.1 licensed |
| M2 | `test_a_fit_outside_any_keyed_axis_stays_descriptive` (13 widenings x 8 rows: n, learners, folds, estimand, arms, known mechanism, covariate ratio, rule learner, intermediate learner, weights, targeting, strength 0.9 and None), `test_a_fit_below_the_event_floor_stays_descriptive`, `test_every_binary_outcome_row_has_an_event_floor` (the floor test now parametrizes every binary row), `test_the_optimal_row_covers_a_known_mechanism_only` (S9 fit), and the reporting test asserts each cell's mismatch apart from the cap | widening `_lr_rows` one axis at a time through a collection plugin: floor None 3 failed, known {T,F} 10, arms {2,3} 9, covariates None 8, estimands None 8, rule learners None 10, intermediate None 10, weighted None 10, targeting None 10, strength None 17 |
| m1 | The split-mean sentence reads "the mean over several splits ... (the study ran five; another repeat count reads licensed on the linearity argument and was not measured)"; the Limitations row gives the T38 argument | |
| m2 | The page: at S7 the committed draws split the bias (mostly regret); at S10 it is 0.17 SD, matching the published optimism, and the committed columns do not split it | |
| m3 | The diagnosis names S4_s0 and S4_s2 as the other zero-gap rows and says what "exact = declared" does and does not explain; it notes the compositions fit had a known g | |
| m4 | Grid: "4,000 replications x n=2,000 per cell, seven gated and three reporting; primary phase on six gated cells: worst standardized bias 0.0540, lowest coverage 0.9455" | `test_method_evidence` grid tests pass |
| m5 | validation-methods: "at least 390 outcomes of each kind in each arm", plus the covariate cap (0.001, or 0.0015 on the strata law) | |
| n1 | Past tense; the sentence names the refusal rate and the conditional coverage | |
| n2 | "0.933 to 0.935" | |
| n3 | No change: the tutorial sentence is true, and the page does not try to tell a reader how to reach licensed limits | |
| binding check | `tests/canonical/property_differential.py` on all 207 cases of this study passed in 57 minutes (-n 4) | |
