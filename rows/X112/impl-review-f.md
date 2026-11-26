# X112 PR f implementation review (commit 6806f8dda, `docs/user-guide/longitudinal.md`)

Reviewed `git show 6806f8dda` on `claude/x112-f-clusters-smart-rules` (worktree
`/home/user/wt-x112-f`). Line numbers are of `docs/user-guide/longitudinal.md` at 6806f8dda.

## Verdict

**Approve after one blocking sentence fix.** Every printed number matches a probe. Plan-review
blocking item 4 (the jackknife sentence) is resolved, and non-blocking items 6, 7 and 8 are done.
One refusal sentence in "Declare a dynamic rule" says more than the code refuses. The other items
are wording and precision fixes.

## Checks run

| check | result |
| --- | --- |
| `sphinx-build -W --keep-going -q -b html docs ... -j 8` | exit 0, no warnings |
| `pytest -q tests/unit/test_documentation_runtime.py -k "user-guide/longitudinal.md"` | 1 passed, whole page 5.5 s (shrunk) |
| `pytest tests/unit -k prose`, links, examples, capability map, settings tests | all pass (35 and 5,523) |
| `python -m tests.prose` | no finding on `longitudinal.md`; advisory long-sentence count only |
| `python -m tests.docs_impact --worktree` | FAIL only on `docs/technical-reference/index.md` (routed by f0's `_support.py` / `_support_rows.py`); owner adds the waiver. `longitudinal-tmle.md` and `longitudinal.md` read ok |
| em dashes, page-narration tells in the added lines | none |
| namespace | new names (`clinics`, `clinic_study`, `clinic_learners`, `plans`, `variance`, `clinic_fit`, `difference`, `smart_*`, `severe`, `first`, `second`, `stayed`, `responded`, `chance`, `trial`, `smart`, `learned`, `learned_value`) appear in no other fence; no later fence reads a rebound name. `frame` is still the n = 2,000, seed 11 panel when the learned example reads it |

## Probes (all on this branch, full size)

| claim | probe | verdict |
| --- | --- | --- |
| `LearnedRegimen` CI 0.735 to 0.811, `supported` | (0.7346, 0.8111), `supported`, row `G47`, 0.39 s | holds |
| treated share 0.97 to 1 and 0.94 to 1; disagreement 3% and 14% | `describe()`: 0.97 to 1, 0.94 to 1; 0.0315 and 0.144 | holds |
| `truth` 0.780 for always | `truth["ey_regimen[always]"]` = 0.7804 | holds |
| refuses `n_folds=1`, `n_bootstrap=`, `repeats=2` | each `CapabilityError` | holds |
| refuses the default library "for the outcome models" | **default `outcome_learner` with `pseudo_learner=LinearRegression()` is accepted** (and so is the default treatment learner). The refusal is on the first time point's regression: `pseudo_learner`, or `outcome_learner` when `pseudo_learner` is not passed (`CapabilityError`: "the first node's regression of a LearnedRegimen is SuperLearner ..."). Owner table row: `longitudinal-tmle.md:1945` | **overstated, blocking 1** |
| a study cannot declare a learned plan | `CausalStudy.estimate(LearnedRegimen(), ...)` raises `CapabilityError` ("not a typed causal estimand") | holds |
| two nodes, binary | owner row `longitudinal-tmle.md:1940` | holds (linked) |
| clinics: 12 clusters of 50, `id` is the clinic | 12 distinct `id` over 600 rows | holds |
| default CI 0.165 to 0.504, df 10, `supported`; jackknife 0.141 to 0.528, `experimental` | (0.1648, 0.5042) 10 `supported`; (0.1406, 0.5284) 10 `experimental`; both fits 0.85 s | holds |
| t on clusters minus 2 below 40; no interval below 3 | `inference.md:524-526`, `:668-670` | holds |
| difference floor 4 cross-fitted, two nodes with dropout; every other estimate experimental below 20 | `inference.md:640-656`; `RegimeMean` at 12 clusters reads `experimental` | holds, with one unstated condition (non-blocking 2) |
| jackknife admissible from 10 cross-fitted, 6 in sample; experimental because no support row lists it | `inference.md:756-763`. The cross-fitted study ran the jackknife only from 10 clusters, because its five folds need 2 clusters each (`few-cluster-floor-cross-fitted-ltmle.md:32`) | holds; precision in non-blocking 3 |
| jackknife: parametric nuisances only, two clinics per fold, table linked | `inference.md:735-745` | holds; the stated reason is wrong (non-blocking 4) |
| `weights_estimated=True` changes no number, reads `experimental` | `make_longitudinal_weighted(n=2000, seed=1)`, cross-fitted: identical CI (0.2497, 0.4186); `supported` (`G04`) against `experimental` ("differing on weighting") | holds; wording in non-blocking 5 |
| `LongPanel(weights_estimated=)` exists | in the signature | holds |
| discharge tutorial: 100 teams, compares with a fit without `cluster=` | notebook section "What goes wrong when teammates are treated as independent" | holds |
| SMART 0.438, CI 0.375 to 0.495, `supported` | 0.43755 (0.3753, 0.4951), `supported`, row `G21`, 0.25 s. True difference from the law is 0.410, inside the interval | holds |
| summary reads "known (declared)" on both lines | `Treatment model: known (declared)`, `Censoring model: known (declared)` | holds, but not printed by the fence (non-blocking 6) |
| `stayed_2` explanation: the design takes one dropout column per time point | `censoring=("stayed",)` raises `DataError` "pass one censoring column per time point"; `("stayed", None)` raises too. Leaving `stayed_2` out of `censoring_probabilities` fits a censoring model and the label falls to `experimental` | holds |
| a time point left out of a mapping gets a model | owner `longitudinal-tmle.md:1769` | holds |
| zero chance for the arm taken refused | `DataError` "gives probability 0 to the arm that 323 at-risk unit(s) took" | holds |
| plan needing a zero-chance arm refused | `DataError` "regimen 'always' is not identified ..." | holds |
| product outside `g_bounds` refused; default lower end 0.01 | `g_bounds=(0.4, 1.0)`: `CapabilityError` "leaves the truncation bounds ... first at node 2"; `DEFAULT_LONGITUDINAL_G_BOUNDS = (0.01, 1.0)` | holds |
| `mechanism_law=` beside varying weights | owner `longitudinal-tmle.md:1838-1843` | holds (linked) |
| known-mechanism study: 1,000 samples of 2,000 rows, every chance declared, same estimates as R `ltmle` | study page: 1,000 x 2,000, same law (retention 0.9/0.8, second arm 0.3/0.6), paired difference about 1e-10 | holds |
| sequential-offers: three-level offer, three time points, estimated consent model | owner `longitudinal-tmle.md:1873-1875` and the notebook | holds |
| bootstrap paragraph: diagnostic below the floor, experimental at or above it | `inference.md:582` | holds; see non-blocking 7 |

## Blocking

1. **`:359-363`, the learned-rule learner refusal is broader than the code.** "Pass a single learner
   for the outcome models yourself: the default library ... so the fit refuses it there." The fit
   refuses a cross-validating learner only for the first time point's regression
   (`pseudo_learner`, or `outcome_learner` when `pseudo_learner` is left out). The default
   `outcome_learner` beside a single `pseudo_learner` runs. Replacement:

   > The fit learns only two time points with a yes-or-no treatment at each. It refuses the default
   > library, or any learner that picks among models by an internal cross-validation, for the model
   > of the first time point (`pseudo_learner`, or `outcome_learner` when `pseudo_learner` is not
   > passed), because that cross-validation would score rules learned from its own rows. Pass a
   > single learner there, as here. It also refuses `n_folds=1`, `n_bootstrap=` and `repeats=`
   > above 1, and a study cannot declare a learned plan, so call `LTMLE` directly.
   > [Learned regimens](../technical-reference/longitudinal-tmle.md#learned-regimens) lists every
   > refusal.

## Non-blocking

1. **`:345-347`, shares as percentages.** "they treat 0.97 to 1 of the people they apply to" reads
   oddly beside "3% of rows" two sentences later. Write "By fold, they treat 97% to 100% of the
   people still following them at the first time point and 94% to 100% at the second." ("still
   following them" matches the owner's rows at risk at node 2, `longitudinal-tmle.md:1930`.)

2. **`:1340-1342`, the `supported` reading needs parametric learners.** On cross-fitted `LTMLE`
   below 20 clusters an adaptive learner, the default library among them, reads "not measured with
   an adaptive learner" (`inference.md:610-616`). A reader who drops the explicit learners gets
   `experimental` at 12 clinics. Replacement for the sentence:

   > A simulation study measured this difference, on a cross-fitted fit with two time points,
   > dropout and parametric models such as these, at every count from 4 clusters, so it reads
   > `supported` here. With the default learner library it reads `experimental` below 20 clusters.

3. **`:1350-1352`, say what "met their criteria" means and where it was tried.** The cross-fitted
   cells ran the jackknife only from 10 clusters (five folds of at least 2), and the criterion is
   non-inferior coverage. "Like this one" also hides that the study used five folds and this
   example two. Replacement:

   > The few-cluster studies compared it with the default interval on the same samples. Its
   > intervals covered the true value no less often than the default's, within 3 percentage points,
   > at every count they tried: from 10 clusters on a cross-fitted fit with five folds and from 6
   > on a fit in sample.

4. **`:1353`, the reason for "parametric only" is wrong.** "It refits the same models, so it
   accepts only parametric ones" is a non-sequitur: refitting does not imply parametric. The owner
   reason is that its justification needs models with a fixed set of coefficients
   (`inference.md:727-733`). Replacement:

   > Its justification holds only for models with a fixed set of coefficients, so it accepts only
   > parametric ones such as the logistic and linear models here, and every fold must hold at least
   > two clinics;

5. **`:1365-1366`, the causal "so" runs the wrong way.** "It changes no number, so the standard
   error still leaves out the error of that model" makes the second fact follow from the first.
   `data-design.md:23-25` gives the actual reason. Replacement:

   > `weights_estimated=True`. cleverly never sees the weight model and treats the weights as fixed
   > numbers, so the flag changes no number and the standard error still leaves out that model's
   > error. The fit then reads `experimental`.

6. **`:1434-1435`, restated output the fence does not print.** The summary is not printed, so
   "the summary reads 'known (declared)'" points at nothing the reader sees. Either write
   "`smart_fit.summary()` reads 'known (declared)' on its treatment model and censoring model
   lines", or drop the clause.

7. **`:627-628`, "gives the floors" overclaims.** The new section gives the floors of the fit it
   shows (4 and 20) and links the rest; the in-sample floor of 6 the old paragraph named is now only
   behind that link. Write "[Clustered units and survey weights](#clustered-units-and-survey-weights)
   gives the floors for a fit like the one there and links the full table."

8. **`:1445-1447`, define `g_bounds` and say it refuses.** A data scientist meets `g_bounds` here
   for the first time on this section. Replacement:

   > The fit refuses a person whose product of declared chances over time points falls outside
   > `g_bounds`, the limits it puts on each person's chance of following the plan; the lower end is
   > 0.01 by default. With many time points the product falls fast, so pass a lower end below the
   > smallest product, such as `g_bounds=(1e-8, 1.0)`.

   (Precisely, the check reads the rows that follow a plan, `longitudinal-tmle.md:1803-1806`; "a
   person ... following the plan" keeps that.)

9. **`:1381-1431`, the trial fence (50 lines).** It cannot lose much: no dataset helper builds a
   SMART, the first-node and `stayed_2` columns are what keep the fit `supported`, and the mapping
   form needs a column per level. Two changes help the reader more than cutting would:
   - Split it in two fences at the `trial.loc[...]` line, with one sentence between them such as
     "On your own trial you would already hold these columns; the declaration is what changes." The
     reader then sees the part to copy (design and fit, about 22 lines) on its own.
   - Inline `chance` into the `recovered` draw (saves a line and a name).
   Do not drop `pseudo_learner`: its default is the outcome learner, and `LogisticRegression`
   raises on the continuous first-node target.

10. **Optional, `:1455-1457`.** The study sentence could add its coverage (0.948 for the difference
    over 1,000 samples) so the reader learns the interval was checked, not only the agreement
    with R.

## Persona read (data-scientist card)

- "Clustered units and survey weights" leads with what to do (`cluster=`) and why, defines the
  jackknife in one plain clause, and explains the third printed field. The terms it leans on (fold,
  `supported`, `experimental`) appear earlier on the page. It does not say when a reader would pick
  the jackknife over the default; that is acceptable, since no owner page recommends it.
- "Known treatment and dropout chances" defines a sequentially randomized trial by what it does,
  states the declared chances before the code, and explains the only odd column (`stayed_2`).
  `g_bounds` and `mechanism_law=` are the two undefined names; item 8 covers the first, and the
  second is linked to its explanation.
- The learned-rule example now prints its label and reads its description in plain shares. Item 1
  makes the shares read like the rest of the paragraph.
- Every new paragraph is at most six sentences.
