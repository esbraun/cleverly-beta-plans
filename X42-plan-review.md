# Review of the X42 plan (rev 1)

Reviewer: Opus plan-review agent. Base: cleverly-tmle `1dd77126`. Inputs read: `CLAUDE.md`,
`docs/roadmap.md` X42 (lines 592-608), B3 grid row (129), X68 (928-945), the plan, and the
repository files named below. Probe scripts are in
`/tmp/claude-0/-home-claude/b19c6515-2433-5bb0-b6ba-b1a6fccade7c/scratchpad/x42/`
(`law.py` implements the plan's section 2.2 law exactly as written; `truth_probe.py`, `fit_probe.py`,
`trunc_probe.py`, `gb_probe.py`, `sens_probe.py`, `misspec_probe.py`, `misspec2.py`, `tune*.py`).

## Probe results (summary)

The plan's law, as written, at n = 12,000 (seed 1) and over 8 seeds at n = 20,000:

| quantity | value |
| --- | --- |
| exact truth (48-node `hermegauss`, 2^4 engagement paths) | none 0.4833, discount 0.3153, shipping 0.5104, win-back 0.4222, win-back-then-ship 0.4453 |
| Monte Carlo check (4e5 draws, no censoring) | discount 0.3163 +- 0.0007, win-back 0.4226 +- 0.0008. Truth method is sound |
| followers through week 3 (n = 12,000) | none 4.0%, discount 2.5%, shipping 2.8%, win-back 6.1%, win-back-ship 5.0%; censored by week 3: 13.8% |
| effective n at node 3 (`support().to_frame()`) | none 428, discount 239, win-back 728 |
| smallest declared cumulative product | 0.25^3 = 0.0156 (discount plan, engaged throughout) |
| runtime per fit (n = 12,000, `n_folds=2`, logistic/linear learners) | LTMLE 0.6 s, SDR 0.6 s, gcomp 0.4 s, IPW 0.4 s; truncation curve 0.5 s |
| SE of a static-plan contrast vs none | about 0.037; win-back vs none about 0.026 |
| paired win-back minus discount | SE 0.032 via `result.contrast`, against 0.045 for the unpaired sqrt(se1^2 + se2^2) |
| g-computation minus LTMLE, 8 seeds, n = 20,000 | discount within +-0.007, shipping within +-0.007, win-back 0.000 to 0.004. Mean bias of gcomp: -0.010 (MCSE 0.010), +0.000, +0.002 |

## Findings

### BLOCKER 1. Design constraint 2 (visible g-computation bias) does not hold, and the reason is structural

Evidence. With the plan's law, main-terms `GLM` g-computation agrees with LTMLE to within 0.007 on
every seed (table above), while the contrast SE is 0.02 to 0.04. Two stronger variants did not help:
`misspec_probe.py inter2` (L x tenure coefficient 2.0) and `sq` (a tenure threshold and squared
term) give gcomp minus LTMLE within 0.01 on 4 seeds each. `misspec2.py` (logged probabilities
that also depend on a tenure band, outcome with a tenure jump) gives 0.006 on its first seed.

Why. The logged probabilities depend only on binary `engaged@t`. The inverse probability
`1/g(L_t)` of a binary L is linear in L, so the span of a main-terms logistic `GLM` with an
intercept and `engaged@t` contains each node's clever covariate (almost: the cumulative product
adds L_s x L_t interactions). The logistic score equations then nearly solve the efficient
influence curve equation, so the untargeted ICE plug-in is close to self-targeted. Censoring is
near 1 and mild in tenure, so it does not break this either. In a randomized design whose
probabilities depend on a few discrete strata that the GLM includes, g-computation is expected to
agree with the doubly robust fits. The step-8 narrative "g-computation has a visible bias at the
tutorial's seed" would therefore be false, and the callback relation would fail.

Remediation. Choose one, and record the choice in the plan:

1. Drop the claim. Narrate that the four estimators agree on this randomized design, and give the
   reason above as a stated condition. Show the misspecification failure by citing the registered
   negative control `misspecification_control` on law X of the `sequential-baselines` study
   (`docs/technical-reference/method-evidence/sequential-baselines.md:77`), not by one draw.
   This is the cheapest correct route.
2. Redesign the law so the outcome misspecification is orthogonal to nothing the GLM spans: for
   example, probabilities that depend on a continuous score through a nonlinear map, and an outcome
   regression whose error correlates with that map. Then prove visibility with a committed probe
   of at least 60 seeds (the rule in `docs/development/example-notebooks.md`, "Rules for markdown
   cells"), with the gcomp bias at least about 3 contrast SEs at the documented n. Expect to need
   n above 12,000 or a larger effect, and re-check runtime and positivity after the change.

### MAJOR 2. Design constraint 1 fails at the stated coefficients, and its wording contradicts itself

Evidence. Truths above: none 0.483 > win-back 0.422 > discount 0.315. The ordering is monotone
decreasing in the number of discounts, the opposite of the constraint. `tune.py` shows that the
fatigue term `-0.35 D` on the total discount count dominates. Even at fatigue 0.1 and a discount
engagement effect of 1.3, win-back is 0.485 against none at 0.483. Engagement reaches Y only through
L_4, so discounts in weeks 1 and 2 help only through persistence. `tune2.py` counts fatigue only for
discounts sent to engaged customers. That gives win-back 0.502, none 0.483, discount 0.377, and
win-back-then-ship 0.517. The ordering is then non-monotone, but the win-back vs none margin is
0.019 against an SE of about 0.026. The wording "static discount beats no offers through
engagement but loses through fatigue" does not say which way the net comparison goes.

Remediation. Replace constraint 1 with explicit inequalities and margins on the truths. One example
is "win-back minus none >= 0.05, win-back minus discount-every-week >= 0.08". Change the
structure, not only the coefficients. Fatigue among engaged customers is one candidate (above).
Another is an outcome that reads cumulative engagement. Say which inequalities the notebook narrates
from truth only, and which from the fit. Under the guide, a fitted relation needs a 60-draw sweep.
It must hold on at least 90% of draws, or the reading must say "on this draw". Note that static
free shipping is the best plan under both the stated and the tuned law. The narrative must
accommodate that, or the law must change it.

### MAJOR 3. The truncation-curve step has no coherent reading on a declared-mechanism fit

Evidence (`trunc_probe.py`, `gb_probe.py`).

| request | result |
| --- | --- |
| fit at `g_bounds=(0.01, 1)` (default) | runs. The plan's section 7 finding (i) came from the prototype law, not this law |
| fit at `g_bounds=(0.02, 1)` or `(0.05, 1)` | `CapabilityError` from `preflight_known_mechanisms` (`src/cleverly/longitudinal/sequential.py:1130-1160`): "Truncating a known design mechanism moves the estimate with no variance reason" |
| `truncation_curve(bounds=[0.001, 0.002, 0.005, 0.01])` on the `(0.001, 1)` fit | flat: 0 truncated score cells at every bound |
| `truncation_curve(bounds=[0.02, 0.05])` on the same fit | runs, truncates 73 and 551 score cells, and moves the discount contrast by +0.0012 and -0.0016 |

So the curve either shows nothing or replays bounds that the fit itself refuses for the same
design. The second outcome contradicts the refusal rationale in
`docs/technical-reference/longitudinal-tmle.md:715-720`. This is a library inconsistency. It
probably belongs in the remediation queue at tier d ("a diagnostic ... that misleads") or tier e.
X42 should not resolve it.

Remediation. (a) Report the inconsistency to the orchestrator as a candidate remediation row.
Do not fix it inside X42. (b) In the tutorial, run the truncation curve on a fit where truncation has
a meaning. One option is a secondary "logs unavailable" analysis that estimates the offer mechanism
(no `treatment_probabilities=`) with seeded learners, labelled as a descriptive estimator change.
Another option is to keep the declared fit and use a grid below 0.0156 only. In that case, say that
the curve can move only through the estimated censoring factor, and print that it is flat. Do not
show a curve that truncates a declared design. Whichever is chosen, the callback must pin it.

### MAJOR 4. The plan does not follow the tutorial-notebook contract in `docs/development/example-notebooks.md`

The plan never cites this page. The page governs every tutorial notebook. These items conflict with
the plan or are missing from it:

| guide rule (file: example-notebooks.md) | plan |
| --- | --- |
| "Keep the whole notebook under 60 seconds" (Rules for code cells) | says 90 s (plan line 119). The probes show the fits are well under 1 s each, so 60 s is easy. Use 60 |
| the cell outline: `title`, `plan`, `setup`, `data`, `association`, `protocol`, `identify`, one id per fit, `failure-mode`, `assessment`, `sensitivity`, `trust`, `where-next` | the 12-step outline has no `assessment`, no `sensitivity`, and no `trust` step, and no cell ids |
| sensitivity: run the analysis the table names for the fit | `sens_probe.py`: on this fit `assess()` lists every `sensitivity.*` operation as unavailable, and `simulated_confounding` is not on `AssessmentReport`. The longitudinal row prescribes "refit without one recorded covariate at a time" (a benchmark, not a bound). With a declared offer mechanism, unmeasured confounding of the offer cannot arise. Censoring by consent loss is the assumption at risk. The plan must say which analysis runs, or which outline row it omits and why (the guide allows only stated deviations) |
| trust step: each cited study row names the law, the nuisance construction, the outcome type, the fold layer, and the role | plan section 4 says only "links the page beside each method". The nearest rows are `known-node-mechanisms-ltmle` (a two-node binary SMART, declared treatment with estimated censoring, follower-stratified regressions) and `sdr` known-mechanism fast tests. They do not cover three levels, three nodes, or `n_folds=2`, and the trust table must say so |
| protocol: start from a helper, and "Write a new StudyProtocol only when neither helper fits" | a new `offers_protocol()` is justified, but the guide's helper table and the data-step table need an offers row |
| each code cell is followed by a "What this output tells you" reading. Narrated decimals are printed. Sweep numbers go in `UNPRINTED_DECIMALS` with their probe | not mentioned |
| a reading that compares two estimates uses `result.contrast` and does not compare against the larger SE | step 7 shows an "unpaired interval" foil. This is allowed only as the page's printed failure mode (row 9). Print both SEs (probe: 0.032 vs 0.045) and name it that way |

The runtime registration in plan section 2.4 is also wrong (`tests/unit/test_documentation_runtime.py`
row). A tutorial needs no edit to that module. `tutorials()` discovers
`docs/examples/<stem>.ipynb` (`tests/unit/tutorial_semantics/__init__.py:80-88`). The only
registration is `tests/unit/tutorial_semantics/sequential_offers.py` with `check(namespace)`.
`Shrink` applies only to `PRELUDES` documents. A tutorial runs at its documented size with no
shrink (`test_tutorial_semantics_at_documented_size`). A `PRELUDES` entry for a tutorial fails
`test_every_tutorial_has_one_semantic_assertion` (`test_documentation_runtime.py:276-278`). No
explicit time budget exists in the test module. The budget is the guide's 60 s. The stamp gates
are parametrized over `tests.documents.NOTEBOOKS`, so they need no edit either.

Remediation. Add `docs/development/example-notebooks.md` to the plan's source list. Rewrite
section 2.3 on its cell outline with cell ids. Add the `assessment`, `sensitivity` (or a stated
omission), and `trust` steps. Set the budget to 60 s. Delete the `test_documentation_runtime.py`
row from section 2.4. Follow the guide's "Convert a tutorial" steps 3-10 for execution and checks,
including the line-ending check.

### MAJOR 5. The examples contract says one program, and the plan edits only one of the three places that say it

Evidence. `docs/README.md:18-25`: "carries nine tutorials ... All nine share one narrative ... A
new tutorial joins that program rather than inventing a scenario." `docs/examples/index.md:3-5`:
"These tutorials follow one program". `index.md:29-30`: "The tutorials use observational
assignment." `docs/roadmap.md:941` (X68): each new page needs an index row with its question,
its method entry, and the failure mode it shows. The cell outline's `failure-mode` step reads
"the failure mode the examples index names for this tutorial".

Remediation. Add `docs/README.md` to section 2.4. Restate the contract: the navigation program,
plus the applied commercial pair that X42 requires. Recount the tutorials. In `index.md`, scope
"These tutorials follow one program" and the "observational assignment" paragraph to the health
program. Give the new section the same four columns (tutorial, question, method entry, failure
mode). Add the notebook to the `toctree`, or `-W` fails on an orphan document. Add the reverse link
from the method entry (`sequential-baselines.md`, as planned, and the known-node-mechanisms section
of `longitudinal-tmle.md`).

### MAJOR 6. A fast-test gap: sequential IPW (and g-computation) on declared offer probabilities

Evidence. `docs/architecture-invariants.md:681-683`: "A unit, integration, or end-to-end test in
the fast tier must cover the behavior a guide shows, or a registered validation study must cover
it." `tests/unit/test_known_node_mechanisms.py` covers LTMLE, and
`tests/unit/test_sdr_known_mechanisms.py` covers SDR. A grep for `treatment_probabilities` or
declared factors in `tests/unit/test_sequential_baselines*.py` and `test_long_panel.py` found no
test of `SequentialIPW` or `SequentialGComputation` on declared node factors. The IPW summary of the
probe prints "known factors (declared, no learner)" and reports an `influence_curve` interval, so
the path ships and the tutorial would show it.

Remediation. Add to X42a two exact-law fast tests in the style of the known-node tests. The first
is IPW on a declared three-level factor and an estimated censoring GLM, which equals the g-formula
on an exact law and equals IPW with a learner that returns the declared values. The second is a
mutation control in which a wrong declared column moves IPW. That keeps "no registered study"
(finding 9) defensible.

### MAJOR 7. The censoring rule mixes a hypothetical strategy with an event that ends the outcome

Evidence. Plan line 60: "consent withdrawal or account closure before week 4: censoring under the
hypothetical strategy (purchase had tracking continued)". A closed account cannot place a
full-price order. "Purchase had the account not closed" is a different and doubtful estimand, not
"had tracking continued". Consent loss hides an outcome that exists. Closure removes the outcome.
The law has one `active` variable for both. A related point: codes are "valid until the next send",
and week 3 has no next send. A week-3 code is then redeemable in week 4, which is the outcome week,
and the law does not model it.

Remediation. Define censoring as tracking-consent withdrawal only. Treat account closure
compositely, as no full-price order, or exclude it by eligibility for the window. Draw closure
separately in the law if it is kept, and put it in the truth. Make the code validity explicit, for
example "each code expires at the end of its week". Then "a redeemed code in week 4" cannot arise,
or it is defined.

### MINOR 8. The held-out pilot: interpretation and arithmetic

Evidence and remediation.

- The roadmap says "a held-out applied pilot where data access permits". The condition fails, so
  no applied pilot exists. The synthetic fresh-cohort draw is acceptable as a "synthetic deployment
  check". It must not be called an applied pilot. The tutorial and the PR must state that no applied
  data access exists. X42 closure then records the condition as unmet.
- `RegimeContrast` reports only `ate_regimen[...]` (probe output). A pilot under one plan measures a
  level. Fit or report the level (`RegimeMean`, or `ey_regimen[win_back]`) before step 11.
- The pilot and the estimation sample are independent, so compare them on the difference, with SE
  sqrt(se_fit^2 + se_pilot^2). A pilot binomial interval alone does not compare the two.
- A "consented pilot panel with no loss" is a selected population in reality. State it as a design
  condition of the check.

### MINOR 9. Skipping a registered study is justified, provided findings 1 and 6 are fixed

The tutorials add no estimator, interval, or status. The fit behaviour they show is covered by the
`known-node-mechanisms-ltmle` and `sequential-baselines` studies and the fast tests above
(`testing-strategy.md`, "What belongs in the fast suite"). The truth functions are exact-law
checks, which belong in the fast tier. The skip fails only if the tutorial asserts a method property
from its own draw, such as the g-computation bias of finding 1. The guide forbids that.

### MINOR 10. "Available history" and "confounders" are not protocol fields

`StudyProtocol` has no field for them (example-notebooks.md, protocol table). The roadmap requires
both statements. Print `study.data.history_names(t)` for t = 1, 2, 3 (probe:
`('tenure', 'engaged@1', ...)`), and name the confounders in `assumption_rationale`. Have the
callback assert the printed history.

### MINOR 11. The plan's probe statements are stale for its own law

Section 7 (i) and constraint 3 say the tutorial must pass `g_bounds` below the smallest product.
At the stated law, the default `(0.01, 1)` runs, because 0.0156 > 0.01. Bounds of 0.02 and above
are refused (finding 3). The "1.5% followers" constraint holds with room to spare (2.5% is the
smallest). Record the measured shares, and re-measure after the finding 1 and 2 retuning.
Probabilities below about 0.21 per node push the product under 0.01.

### MINOR 12. Roadmap edits

X42b plans to delete the X42 section. `docs/roadmap.md:940` (X68) links to
`#x42-applied-tutorials-for-offers-and-pricing`, and line 111 names "the two applied tutorials".
Rewrite both in X42b, or the link test fails. X42a's partial edit is consistent with "open work
only". Leave the anchor heading unchanged in X42a.

### MINOR 13. The truth tests need witnesses that can fail

The "rule sign flip changes the truth" control cannot fail for a correct and an incorrect truth
alike, so it is not a nonzero witness in the CLAUDE.md sense. Use mutations that the Monte Carlo
comparison must reject:

- a truth that applies the rule to L_{t-1} instead of L_t;
- a truth that drops the week-3 discount from D;
- a truth that weights by censoring.

Each one must move by more than 4 MCSE at the chosen draw count. Pick that count so the
comparison runs in a few seconds. For example, 2e5 draws reach a 0.001 MCSE, and the probe ran
4e5 draws in about 1 s.

### NIT 14. Smaller points

- Exact truth for the five deterministic plans needs only 2^4 engagement paths, because the offer
  path follows from the rule. The 3^3 offer enumeration is needed only for the natural course or a
  stochastic plan. Use `np.polynomial.hermite_e.hermegauss` as `longitudinal_truth` does
  (`src/cleverly/datasets/longitudinal.py:225`).
- LTMLE and SDR agree to 3 decimals in every probe. The step-8 table should say why: with every
  offer factor declared, both are consistent for any outcome regression, and their remaining
  difference is the targeting step, not robustness.
- Do not add `make_sequential_offers` to `GENERATORS`. `test_datasets.py:288` assumes the
  wide-frame `(n, seed)` contract. List it in `docs/api/datasets.md` as planned.
  `EXAMPLE_TARGETS` (`tests/unit/test_documentation_api.py:39-89`) needs no change, because the new
  dataset functions are not on the task spine.
- X42b is an outline that depends on the unmerged X40. It needs its own plan review when X40 lands.
  Its stated refusals (IPW of an MTP; a fixed continuous path is not pathwise differentiable) match
  `sequential-baselines.md` (Refusals).

## Requirement trace (roadmap X42, offers half)

| requirement | status in the plan |
| --- | --- |
| categorical and dynamic rules, randomized offers, feedback, censoring, paired comparisons | present. Fix the censoring definition (finding 7) |
| time zero, eligibility, versions, history, confounders, horizon, interference | present, except that history and confounders need a printed home (finding 10) |
| synthetic law with known truth | present, and the truth method is sound (probe). The design constraints fail (findings 1, 2) |
| held-out applied pilot where data access permits | reinterpret and label it (finding 8) |
| when TMLE, SDR, g-computation, or IPW is appropriate, and why answers differ | the planned demonstration is false on this design (finding 1) |
| stagewise support and truncation diagnostics, with the truncation curve labelled descriptive | support works. The truncation curve has no coherent reading yet (finding 3) |
| acceptance: both notebooks execute in the documentation build | met only after X42b. The X42a mapping needs finding 4 |

## Verdict

**Revise.** Rework the law and narrative for findings 1 and 2. Resolve the truncation step
(finding 3). Rebase the notebook plan on `docs/development/example-notebooks.md` (finding 4). Add
the examples-contract edits (finding 5), the IPW declared-factor fast test (finding 6), and the
censoring definition (finding 7). The machinery, runtime, positivity, and truth method are
otherwise feasible: every fit takes under 1 s at n = 12,000, and support is adequate.
