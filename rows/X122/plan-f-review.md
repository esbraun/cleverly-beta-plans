# X122 (f) plan review: a learned rule over two decisions (plan-f.md rev 1)

Reviewed at cleverly-tmle `f1b5596c`. Probes were run with `PYTHONPATH=. .venv/bin/python` on
`tests.studies._learned_regimen_law` (draw seed 7, fold seed 11, declared learners, unless a
finding says otherwise). The probe scripts were scratch files and have been deleted. Each finding
quotes the output it rests on.

**Verdict: implement after changes.** One blocker (a false cutoff that the page would narrate)
and five majors. None of them changes the page's main fit, its target or its study row.

## Check 1: section 0 against the code

Confirmed: fit time 0.45 s; `ey_regimen[learned regimen]=0.589, 95% CI [0.547, 0.629]`, support
`supported`, row `G47`; harness truth 0.55368; optimal value 0.55792; static values 0.43709 /
0.45856 / 0.46005 / 0.26350; `describe()` disagreement 0.0535 and 0.0791; `assess()` 16 rows,
0 need attention, with `score_equations` passed, `support` completed (ESS ratio 97.1%) and
`nuisance_models` completed. The unavailable rows name F27 (truncation curve, refute), F16 (bounds,
E-value, benchmark, missingness, tipping, marginal bounds) and F13 (simulated confounding).
`covariate_balance(...).average(over="history")`, `diagnostics.influence()` (effective rows 357.7)
and `plotting.weights` run. `LTMLE.fit` has no protocol keyword
(`src/cleverly/longitudinal/estimator.py:6455`). `CausalStudy` refuses a learned regimen
(`src/cleverly/study.py:5871`). The best-rule cutoffs are 0.0833 and 0.5833 for
telemonitoring, and 0.236 (`W2=0`) and 0.326 (`W2=1`) for navigation. The raw path rates on seed
7 are as stated.

Two statements are wrong or misleading: the "-0.25" cutoff (finding 1) and the sentence that "the
raw rates rank 'both' far above its true value" (finding 3).

## Findings

### 1. blocker: the "navigation alone" cutoff is wrong, and the first-rule lesson has no printed source

Section 0 says "Navigation alone helps above readiness -0.25". The value -0.25 is where the direct
logit term `0.3 + 1.2 W1` changes sign. It leaves out navigation's effect through `self_care_14`:
navigation lowers `L2` by 0.8, and `L2` enters the outcome logit with coefficient 0.3, so the
total change is a further -0.24 on the logit scale. The probe evaluated `law._arm_values` with
node 2 held at a fixed arm:

```text
a2 fixed 0  w2 0  cut -0.050    a2 fixed 0  w2 1  cut -0.048
a2 fixed 1  w2 0  navigation never helps    a2 fixed 1  w2 1  never helps
```

If telemonitoring is ignored (nobody gets it), navigation helps above readiness of about -0.05. If
everyone gets telemonitoring, navigation never helps. Under the best telemonitoring rule the
cutoff is 0.236 or 0.326. The lesson "the first rule depends on the second" holds, but the
contrast it quotes is false. The outline's `first-rule` row also leaves the cell undecided
("markdown, maybe a short code cell"). A narrated decimal must be printed in its own section
(`docs/development/example-notebooks.md:86-93`), and the cutoffs printed by the data step sit in
another section.

Fix: correct section 0. Define the cutoff "that ignores the second decision" explicitly: nobody
gets telemonitoring, as computed above. Optionally also give the "everyone gets telemonitoring"
case, under which navigation never helps. Compute these cutoffs by root-finding in
`make_two_decision_rules`'s truth dict, beside the best-rule cutoffs, for example as
`navigation_cutoff_without_telemonitoring` by `lives_alone`. Give `first-rule` a code cell that
prints them next to 0.24 and 0.33. Pin both cutoffs in the dataset test, against
`law._arm_values` with a fixed node-2 arm.

### 2. major: the fixed-plan lesson invites a comparison that the page cannot support, and on this draw its estimates rank the plans against the truth

The probe fitted the four static plans with the study's learners (seed 7, `random_state=11`):

```text
neither 0.483 [0.435, 0.531]  (truth 0.437)    second 0.463 [0.419, 0.508] (truth 0.459)
first   0.429 [0.386, 0.473]  (truth 0.460)    both   0.264 [0.230, 0.300] (truth 0.264)
ate_regimen[first vs neither] = -0.054 [-0.118, 0.010]   (truth +0.023)
```

Every row reads `supported` (G02). On this draw the estimates rank "neither" first and "first
only" third, while the truth ranks "first only" first and "neither" third. Printed beside the
learned estimate 0.589, these estimates invite readers to compute differences such as
0.589 - 0.483, which have no interval (X11 (b2): `learned.py:275`, "a LearnedRegimen is fitted
alone"). The fit also prints its own `ate_regimen` rows, which say nothing about the learned
rules. The planned reading, "the learned rules' value is above every fixed plan's true value",
compares truths only, and the data step's truth dict plus `truth-check` already give it without
any fit. The Comparisons rule (`example-notebooks.md:166-177`) keeps a comparison only when it
teaches a real distinction.

Fix: drop the fixed-plan fit. Put the truth comparison in one sentence of the `truth-check`
reading (the learned rules' true value 0.554 against the best fixed plan's 0.460), with the
sentence that the page gives no interval for the difference because a learned regimen is fitted
alone. If the row wants a fixed-plan fit anyway, the reading must narrate the ranking reversal
above, report only the fit's own `RegimeContrast` intervals, and say that no estimate on the page
compares a fixed plan with the learned rules. That costs more words than it teaches. Remove
"Fixed-plan fit: each interval and support label as narrated" from section 3 to match.

### 3. major: the association landmark rests on a pattern that seed 7 shows and the law does not

Raw rates among completers, by observed path, against each fixed plan's truth:

| path | seed 7 | limit (n = 2,000,000) | truth | raw above truth, 200 draws |
| --- | --- | --- | --- | --- |
| neither | 0.459 | 0.401 | 0.437 | 3% |
| second only | 0.470 | 0.473 | 0.459 | 73.5% |
| first only | 0.479 | 0.500 | 0.460 | 92.5% |
| both | 0.360 | 0.341 | 0.264 | 100% |

The raw ranking equals the true ranking on 70% of draws, so the naive reading usually picks the
same plan order. Only the level of "both" is reliably wrong (+0.077 in the limit). On seed 7,
"neither" sits above its truth, which happens on 3% of draws, and the naive difference first only
minus neither (0.020) is smaller than the true one (0.023). On the sweep that naive difference is
too large on 200/200 draws (limit 0.100 against 0.023). Section 0's "rank 'both' far above its true
value" is also wrong as worded, since "both" has the lowest raw rate. The outline asks for "the
naive difference beside the known answer" (`example-notebooks.md:111`), and the plan prints four
rates.

Fix: name the seeds in the plan before the first execution. With seed 7, the reading and the index
row claim only the relation that holds on every draw: patients who completed both look better
(0.360) than both would make them (0.264). The reading must not say that the raw rates in general
sit above their truths. If a naive difference is printed, use one whose direction holds on at least
90% of draws and on the page's draw, or quote it "in this sample". Keep the callback's one asserted
relation (raw "both" above its truth). Reword section 0.

### 4. major: the protocol step breaks the outline's protocol rule as written, and the plan starts from a helper of another design

Every program tutorial records its protocol through `CausalStudy`, and the callback asserts it with
`assert_protocol_recorded(NOTEBOOK, cell, protocol, *results)`. The probe surveyed every notebook
and callback: only `plots` (the documented exception, `example-notebooks.md:141-144`) and twins do
not. The protocol step says "Every result fitted from a study that carries it stores its
fingerprint" (`:193-194`). The plan's printed record is carried by no result, and no exception
covers that. The plan has three further problems:

- It derives the record from `longitudinal_navigation_protocol()`, whose design is navigation at
  discharge and day seven, with a top-box score outcome and navigator-capacity rationale (probe of
  `summary_lines()`). This page's second decision is telemonitoring at day 14 with outcome
  `home_30`, so nearly every field changes. The rule says "Write a new `StudyProtocol` only when
  neither helper fits" (`:227-228`), and neither fits.
- Section 3 has no protocol assertion: neither `assert_protocol_recorded` nor `changed_fields`,
  which every `replace`-derived record needs (`:238-240`).
- The `protocol` row still deliberates ("the two program plans stay only if the page reports
  them; decision: ...").

Fix: add `two_decision_rules_protocol()` to `cleverly/datasets/two_decisions.py`, following the
`team_readmission_protocol` and `heart_failure_protocol` precedent. Its fields are the learned
strategy, the telemonitoring version, `home_30`, and intercurrent events that match the law, which
has no death or readmission event of its own. Print it with `summary_lines()`, with one sentence
that a direct fit does not store it. In `example-notebooks.md`, beside the `plots` paragraph, add
the exception: a learned two-node regimen is fitted with `LTMLE` directly, because `CausalStudy`
cannot declare it (X11 (b2)), so the page prints the record and no result carries its fingerprint.
In the callback, call `assert_protocol_recorded(NOTEBOOK, "protocol", protocol)` with no results,
and assert that the result carries no fingerprint, for example in the `summary(detail="full")`
line. Use `changed_fields` only if the page still derives the record with `replace`. Dropping the
protocol step entirely is the other acceptable route, and it needs the same exception sentence.

### 5. major: the new sensitivity-table row does not say why the covariate-drop refit is not run

The dose-response row (`example-notebooks.md:319`) is a valid precedent for "none runs; state the
limit in one sentence in the conclusion". But the longitudinal TMLE row (`:312`) asks for "refit
without one recorded covariate at a time". That refit is not refused: a page can call `LTMLE.fit`
with `baseline=("lives_alone",)`. On a learned regimen it relearns the rules, so each move mixes
a change of target with the omitted confounding. That is the F27 reason, which the plan never
applies to this manual refit. The planned row text, "none runs, each refusal stated once in the
conclusion", leaves that gap and would let a reviewer ask for the refits.

Fix: word the row as "none runs: every `cleverly.sensitivity` entry and `refute()` refuse (F16,
F13, F27), and a refit without a covariate relearns the rules, so its move is not a benchmark of
confounding. State the limit in one sentence in the conclusion." Also state each refused check
once (`:352-354`). The plan states refutation in both `assessment` and `interpret`, and the
truncation curve in both `assessment` and the balance lesson. Keep each in one place.

### 6. minor: the node-2 rule figure must use the rows that followed the node-1 rule

The stitched node-2 code of a row is its fold's rule at the fold's chosen node-1 arm, evaluated at
the observed `self_care_14` (`learned.py:795-797`). For a row whose observed navigation differs
from the rule's, that score was drawn under the other arm, so the plotted code means nothing.
`describe()`'s node-2 shares already use only the rows at risk under the rule (technical entry,
"At node 2 the rows at risk are..."). The plan's "against self_care_14 (node 2, by navigation
arm)" leaves open which arm it means.

Fix: plot and print node 2 only for rows that stayed tracked and whose `navigation` equals the
rule's node-1 code, split by that arm, with the true cutoffs 0.083 and 0.583. Build the stitched
codes from public attributes (`result.folds`, `learned_regimen.fold_rules`), not from
`cleverly.longitudinal.sequential.stitch_fold_assignments`.

### 7. minor: specify `learned_regimen_truth` more tightly

The design is sound. For exactness, the node-2 rule must be the sign of an affine function of `L2`,
which needs a stratum-wise main-terms logistic model (harness `grid_pair`, `_learned_regimen_law.py:696`).
The row check is the right gate. Equality with `harness(...).truth` makes the check transitive to
the harness's Monte Carlo tests (`tests/unit/test_learned_regimen_ltmle_harness.py:53-72`), so no
further independent witness is needed. The one-row mutation witness covers the rule check. The
spec still leaves these points open:

- `result.estimator` carries the fit's learners (probe: `LogisticRegression(C=1000000.0,
  max_iter=1000)` and the cubic pipeline). Read and `clone` them from there instead of taking
  caller arguments, or refuse arguments that are not equal to them. A different learner can match
  every sample row and still differ on the quadrature grid. `pseudo_learner=None` means "use
  `outcome_learner`" (`learned.py:446-449`). The function must refuse it or handle it on purpose.
- `frame` duplicates `result.data`. Drop it, or refuse a frame whose columns differ from the
  fit's data.
- State the conventions the port must keep: predictions clipped to [0, 1], a tie going to arm 0 at
  both nodes (`learned.py:705-707`), and rows censored after node 1 carrying node-2 code 0 in the
  row check.
- The docstring must not call the values "exact". The trapezoid rule on 1,001 points is accurate
  to about 1e-5 (module docstring, `_learned_regimen_law.py:92-95`). Compute the cutoffs by
  root-finding, not from grid points with a step of 0.002.
- List the refusals with their order and messages, as `learned_rule_truth` does
  (`datasets/treatment_rules.py:323-346`): `repeats` above 1, weights, another node count, other
  column names.

### 8. minor: the causal graph omits arrows of the law

The planned `text` graph, readiness, lives_alone → navigation → self_care_14 → telemonitoring →
home_30, plus readiness, lives_alone and self_care_14 into home_30, leaves out arrows the law has:

- navigation → home_30 (`a1 (0.3 + 1.2 W1)`);
- navigation → telemonitoring (`0.4 A1` in `g2`);
- readiness and lives_alone → self_care_14 (0.5 and 0.2);
- telemonitoring's effect, which changes with navigation;
- readiness → `tracked_14`, and self_care_14 → `tracked_30`.

It also does not say that readiness and lives_alone have no arrow into telemonitoring. Fix: draw
the graph from `_learned_regimen_law.py:10-20`, and state each missing arrow, as
`example-notebooks.md:157-160` asks.

### 9. minor: doc tables the PR misses

The plan's list (index situation row, toctree, the two "Worked examples" rows, the sensitivity
row, the user-guide sentence, `docs/api/datasets.md`, `object-index.rst`, `docs_map`, the prose
ledger) is right, and these are missing:

- `docs/README.md:25-41`: the longitudinal TMLE row's tutorial list. The counts "twenty
  tutorials" and "Fourteen follow one health program" are already stale, so recount them.
- `docs/examples/index.md:7`: "Twenty-one examples use simulated data" (and "The
  twenty-second").
- `docs/technical-reference/longitudinal-tmle.md` "Learned regimens" (`:1891`): a link back to the
  tutorial. `docs/README.md` states that entries and tutorials link both ways.
- `tests/docs_map.py:448-455`: add the notebook to the longitudinal area's `see=`, so a change to
  `longitudinal/learned.py` flags the page. The new "two-decision data" area alone does not.
- Method-evidence link: the rule asks for the technical entry's "Validation issues special to this
  method" section (`example-notebooks.md:371`, entry `:3697`), which does not mention learned
  regimens. Link both, or add the learned-regimen line there.
- Nit: `EXPECTED_REFIT_CELLS` does not exist. The pin is the callback's `REFIT_CELLS = ()`, read by
  `test_the_derived_refit_cells_are_the_reviewed_ones` (`test_documentation_runtime.py:1139-1150`).
- `README.md:131-148` is a curated list, so adding the page there is optional.

### 10. minor: word budget and narration sources

Sibling pages measure 1,991 (`treatment-rules`), 1,978 (`longitudinal-survival`) and 1,970
(`dose-response`) main-path words of 2,000 (`render_for_reader_review.py`). This page adds two
landmarks (`truth-check`, `rules`), a settings list, five identification conditions and the
sentence on the unstored protocol. Fix: give a per-cell word allocation in the plan, and name what
moves under Go deeper first (the `rules` figure lesson). The `plan` cell's "cutoffs printed in the
data step" quotes a later section. Either quote no numbers there or add `NARRATION_SOURCES`.

### 11. minor: seeds, quoted study numbers, the overlap reading and the rule to deploy

- The seeds paragraph would quote the study's coverage of 0.954 if the interval missed, while
  section 3 says `UNPRINTED_DECIMALS` is empty. Name the seeds now. Seed 7 with fold seed 11 covers,
  which makes the branch moot. Otherwise give the number its `UNPRINTED_DECIMALS` entry and assert
  it against the study summary (`example-notebooks.md:280`).
- The `assessment` reading of the support row (ESS ratio 97.1%) must name the treatment and dropout
  models it comes from and what they cannot see (`:281`). The `kish` reading must say why 357.7
  effective rows differs from that ratio (`:332`).
- The estimate is the stacked value of ten fold rules, not the value of a rule a program would
  deploy. Add one sentence in `interpret` or `where-next`: to score one fixed rule, fix it and fit
  it as `DynamicRegimen(..., rule_kind="known")` on independent records (the F27 alternative in the
  `assess()` reason).

## Checks without a finding

- Check 2, landmarks and cell ids: present (`title`, `plan`, `setup`, `data`, `association`,
  `protocol`, `identify`, `estimate`, `assessment`, `interpret`, `method-evidence`, `where-next`,
  one Go deeper). Printing only the `assess()` rows that ran meets the no-refusal rule
  (`:146-153`). Omitting "Try to break the result" and "What if a confounder is missing?" with a
  statement in the conclusion is allowed by the dose-response precedent, once finding 5 is fixed.
  The weights-and-balance lesson without the truncation curve is correct.
- Check 4, column names against the structural equations: the signs agree with the names. `C1` and
  `C2` are 1 for still followed, as `tracked_14` and `tracked_30` say. `lives_alone = W2` gives
  0.236 living with others and 0.326 living alone. Navigation lowering `self_care_14` is the one
  odd name, and the risks section already confines the page to what the law does. Matching the
  study draw column for column is the right contract, pinned by the planned test. A new
  `cleverly.datasets` module is justified: a docs page cannot import `tests.studies`, the truth
  check of a data-adaptive target needs the truth function, and using the study law is what lets
  the method-evidence row read "the law of this page".
- Check 5, the target: "the stacked value of the fold rule pairs, not the optimal value" matches
  the support limits and the technical entry. The identification conditions, including the
  fixed-limit or margin condition read through disagreement and margins, are stated correctly.
