# X122 part (d) plan: a tutorial on ranking candidate exposures, rev 2

## Rev 2

Resolves `plan-d-review.md` (0 blocker, 4 major, 10 minor); all adopted. Sections below are
rev 1 text except where this list supersedes them.

- M1 (adopted, sections 3, 7): `identify` gives navigation's default row the extra condition "no
  unrecorded factor drives both whether a visit is booked and whether the patient stays home"
  (needs judgment). The chain reading says holding a later practice fixed leaves out the part of
  the effect running through it and can add bias when something unrecorded drives that practice
  and the outcome. The index "mistake" cell says "when one candidate causes another".
- M2 + m6 (adopted, sections 3, 4): the probe `sweep.py` runs 400 draws (seeds 1000-1399, the
  page's estimator settings) and records, with Wilson intervals: coverage of each default row of
  its `adjusted` truth; coverage of the chain navigation row of the total; share of draws where
  the default navigation interval excludes the total; share where follow-up's two estimates differ
  by < 1 SE; share where both null rows have adjusted p > 0.05; share where each naive difference
  lies on the wrong side of the truth by more than its SE; P(any null row raw p < 0.05), the same
  adjusted; mean false discovery proportion with SE and the bound q·m0/m = 0.02. A false lead is a
  rejection of teach-back or home health only. The page quotes them as an illustration on this
  law, states BH's condition (independent or positively dependent tests, not guaranteed here) and
  that it controls neither the chance of any false lead nor the share in one table; no registered
  study (X125).
- M3 (adopted, section 2): seed-0 numbers are redone on the module's draw (the plan's prototype
  drew covariates in another order). The page's lesson rests on the two printed truths (0.0165,
  0.0506) and the chain fit's interval; the callback pins only relations that hold on this draw,
  and the reading qualifies any relation the probe shows holds on < 90% of draws. Navigation's raw
  p < 0.05 with adjusted p > 0.05 on this draw is printed in the multiplicity lesson.
- M4 (adopted, section 7): `example-notebooks.md` "The page outline" names `ranking-exposures` as
  a second exception (no `protocol` cell: `variable_importance` records no study description).
- m5: the "outcome model matches the law" sentence is scoped to the default fit; the chain fit's
  outcome model is slightly off and its correct treatment models carry it (Details dropdown).
- m7: controls are (i) navigation's adjusted value fails the total MC check and (ii) its total
  fails the adjusted MC check; witness for the identity test: follow-up with W-only adjustment
  (0.1037) differs from `adjusted` (0.0984) by > 0.005; `share[c]` and `stayed_home_rate` pinned to
  4 decimals; the residual test's docstring says what it can catch.
- m8: section 2 keys are the shipped `adjusted[c]`, `total[c]`, `share[c]`, `stayed_home_rate`;
  the `total` docstring names each practice's adjustment; the docstring gives the true propensity
  range at the 0.1%/99.9% covariate quantiles; `PRACTICES` listed in `docs/api/datasets.md`; the
  generator does not join `GENERATORS` (like `make_population_impact`).
- m9: `omitted_confounding()` always runs with explicit `cf_y`, `cf_d` from the benchmark; add
  `robustness_value()` on the chain fit's navigation row.
- m10: print only the `assess()` rows that ran and the attention list; the simulated-confounder
  limit is one sentence in the reading.
- m11: `tests/docs_map.py` variable-importance area `see=` gains the notebook; section 7 gains
  `example-notebooks.md`; `validation-methods.md#variable-importance` waived if listed (no change
  needed).
- m12: budget measured after the first readings; sensitivity moves under Go deeper only on the
  outline's condition.
- m13: method-evidence table also links `asymmetric-wald-intervals.md`,
  `refuter-calibration-point.md`, `omitted-variable-bound-standard-error.md`.
- m14: refit cells timed under `scripts/execute_notebook.py` (one thread), under 5 minutes.

No theory, law or scope change, so no second review; the implementation review checks these.

Base: cleverly-tmle `main` f1b5596c (0.2.8). Branch `claude/project-thread-sqe2db` in both repos.
Finding: EC-12 (`rows/X122/reviews/ex-coverage.md`): `variable_importance`,
`variable_importance_plan` and `VariableImportanceResult` are public and no notebook calls them.
Pairs with X114 (a), the user-guide page `docs/user-guide/variable-importance.md` (delivered,
#814). Docs part with one new simulated law in `cleverly.datasets`; no study, no estimator change.

## 0. What was re-checked on current main

Prototype scripts in the session scratch (`/tmp/claude-0/proto/`), run on f1b5596c with the
`uv sync --locked` venv:

- `variable_importance(frame, outcome=..., candidates=5, covariates=3 baseline,
  estimator=TMLE(LogisticRegression x2, n_folds=5, random_state=0))` on 4,000 rows takes 0.35 s;
  the run with `adjust_for_other_candidates=False` the same. `ranking.summary()` prints the table
  with estimate, SE, 95% CI, p-value, adjusted p-value and notes [1]-[3] (asymmetric interval,
  BH condition "which these fits do not guarantee", one fit per candidate). `to_frame()` columns:
  candidate, parameter, psi, std_err, ci_lower, ci_upper, p_value, p_value_adjusted,
  adjustment_set; no `support` column, so every candidate's estimate is `supported`.
- `ranking.diagnostics.support()` is a `CandidateReports` mapping; each value has
  `propensity_quantiles` and `effective_sample_size`. `ranking.sensitivity.robustness_value()`
  returns one `RobustnessValue` per candidate (no table: `CandidateReports.to_frame()` refuses
  with `API_REDIRECTION`, so the cell reads the mapping). `benchmark()` needs `covariates=`.
- `ranking.diagnostics.refute(tests=("placebo", "subset", "random_common_cause"))` at default R
  runs every candidate's refits in 15.7 s on 4 cores (slow tier), verdict `descriptive` everywhere.
- `ranking.assess()`: 8 checks run; `omitted_confounding` at its default strengths needs
  attention; `simulated_confounding` is not run ("needs identification metadata for a backdoor
  parameter"), because `variable_importance` fits the `TMLE` estimator directly, not through a
  `CausalStudy`. The page states that one-sentence limit where its reading needs it (rule: no
  refusal shown as a lesson).
- `variable_importance` takes no `StudyProtocol` (signature at
  `src/cleverly/variable_importance.py:608`), so no result carries a protocol fingerprint. Reported
  to X123 as a public-API gap (section 9, Q1); the page does not print a protocol it cannot record.

## 1. Scope

Ships in one cleverly-tmle PR:

1. `docs/examples/ranking-exposures.ipynb`, titled "Which discharge practices matter: ranking
   candidate exposures with TMLE" (memory `example-titles`: "<subject>: <method>"), executed,
   with its callback `tests/unit/tutorial_semantics/ranking_exposures.py`.
2. A new law `src/cleverly/datasets/discharge_practices.py` with `make_discharge_practices(n,
   seed, backend=...)` and `discharge_practices_truth()`, exported from `cleverly.datasets`, with
   `tests/unit/test_datasets_discharge_practices.py`. Reason for a module rather than an inline
   draw: an exact (quadrature) truth tested against Monte Carlo and a deliberately wrong truth,
   the pattern of `population_impact.py`; and X125 (the registered variable-importance study) can
   reuse a law whose truths are already tested.
3. A probe `reviews/notebook-review/probes/ranking-exposures/sweep.py` and its committed log,
   the repeated-draw source of every sweep number the page quotes.
4. Docs updates (section 7).

Out of scope: any change to `variable_importance` itself; the FDR study (X125); a protocol
argument (X123, Q1). A finding that needs code goes to X123/X124.

## 2. The law and its truths

Health-program story (examples index "The health program"): hospital teams chose, patient by
patient, which of five discharge practices each patient got. The plan asks which practices change
whether a patient stays home for 30 days (`stayed_home`, 1 = no readmission by day 30; the
program already uses "staying home for 30 days" as a variant outcome).

| node | law |
| --- | --- |
| `discharge_risk`, `age`, `prior_utilization` | independent standard normal |
| `transition_navigation` | Bernoulli, `expit(-0.3 + 0.7 risk - 0.3 age + 0.2 use)` |
| `followup_booked` (a follow-up visit booked before discharge) | Bernoulli, `expit(-0.8 + 1.5 navigation + 0.3 risk - 0.2 age)`: navigators book visits |
| `medication_review` (pharmacist reconciliation) | Bernoulli, `expit(-0.2 + 0.5 use + 0.3 age)` |
| `teach_back` (teach-back education) | Bernoulli, `expit(0.1 - 0.2 risk + 0.3 age)` |
| `home_health_referral` | Bernoulli, `expit(-1.0 + 1.0 risk + 0.4 age)` |
| `stayed_home` | Bernoulli, `expit(0.8 + 0.1 navigation + 0.6 followup + 0.3 review - 0.8 risk - 0.3 age - 0.3 use)` |

Teach-back and home-health referral have no effect. Every practice except follow-up depends on
the baseline only; follow-up depends on navigation and the baseline. So the other candidates are
not common causes of one another beyond the baseline, apart from navigation for follow-up.

Truths (risk differences), by product Gauss-Hermite quadrature over the three covariates (40 nodes
per axis, convergence checked against 60) and enumeration of the binary candidates:

- `adjusted[c]`: the parameter of the default fit, $E_{W, A_{-c}}[Q(1, A_{-c}, W) - Q(0, A_{-c},
  W)]$ over the observed joint law of $(W, A_{-c})$. For navigation this holds each patient's
  booking as observed: a controlled direct effect averaged over the observed booking law
  (0.01650, Monte Carlo on 2,000,000 rows 0.016500).
- `total["transition_navigation"]`: $E_W[\sum_{a_2} P(a_2 \mid a_1, W) \bar Q(a_1, a_2, W)]$
  contrasted at $a_1 = 1, 0$, the other practices at their law given $W$ (0.0506).
- For the other four, `adjusted[c]` equals the parameter of the fit with
  `adjust_for_other_candidates=False, covariates=W + [navigation]`, because each is independent of
  the remaining candidates given $(W, \text{navigation})$ and the risk difference is linear in the
  mixing law. The module returns it once (`ate[c]`), and the test checks the identity by
  quadrature both ways. Values: follow-up 0.0984, review 0.0493, teach-back 0, home health 0.

Overlap: the smallest true propensity of home-health referral is small in the tails (fitted min
0.0028 on seed 0; ESS ratio 0.60 treated). The page reads that as the thinnest-overlap candidate;
the generator docstring states the true propensity range at the 0.1% and 99.9% covariate quantiles.

Treatment models: logistic main terms are correct for every candidate's own mechanism given $W$,
and for follow-up given $(W,$ navigation$)$. In the default fit, navigation's mechanism given its
child (booking) is not exactly main-terms logistic; the outcome model (main-terms logistic in all
columns) is correctly specified, so the TMLE is consistent either way. The page says the outcome
model matches the law (a known answer) and that this is what keeps the estimate right when a
treatment model is slightly off; it does not claim either model is right on real data.

Prototype on seed 0, n = 4,000: default ranking follow-up 0.0946 (0.067, 0.122), review 0.0612,
home health 0.0249 (p 0.12, adj 0.20), teach-back -0.0180 (adj 0.21), navigation 0.0172 (-0.013,
0.047; adj p 0.26). With `adjust_for_other_candidates=False`: navigation 0.077-ish on other seeds,
covering 0.0506 (seed 0 value recorded at execution). Naive differences: navigation -0.007 (true
total 0.051), home health -0.111 (true 0), follow-up 0.061. The seed is fixed before writing
(seed 0) and not chosen for its story; the probe gives the repeated-draw rates.

## 3. The notebook

Main path under 2,000 words (gated). Cell ids and content:

| landmark (heading) | cell ids | content |
| --- | --- | --- |
| At a glance | `title` | the question; the answer from the main-path prints (which practices show an effect, with intervals); the caveat that is the page's point: ranking each practice while holding the others fixed hides the part of navigation's effect that runs through the booked follow-up |
| The question | `plan` | the decision (which practices to scale up), the quantity per practice in one plain sentence ("the change in the share of patients who stay home 30 days if every patient got that practice, compared with none"), and a `text` causal graph: W to every practice and to Y; navigation to follow-up; follow-up, review and navigation to Y; no arrow from teach-back or home health to Y; assumed absent U. Prose under it names what each arrow and missing arrow assumes |
| The data | `setup`, `data`, `data-reading` | imports and version; `make_discharge_practices(n=4_000, seed=0)` and `discharge_practices_truth()`; `print(list(frame.columns))`; truth table printed |
| Why a simple comparison misleads | `association`, reading | per-practice difference in stay-home share between patients who got it and those who did not, beside the truth; mean discharge risk by home-health referral to show why |
| Set up the analysis | `identify` (`variable_importance_plan`) | roles (outcome, candidates, baseline covariates), the number of model fits, each candidate's adjustment set; the conditions each row needs (no unmeasured cause of that practice and the outcome; overlap; one meaning of each practice; no interference), each marked "the data can check this" or "this needs judgment". One sentence: `variable_importance` takes the columns directly and records no study description |
| Rank the practices | `estimate`, reading | `variable_importance` with cross-fitted TMLE (5 folds, logistic learners, `random_state=0`, learners with `n_jobs` left at their single-thread default); `ranking.summary()` (the one full summary on the page); then a compact table with the truth beside each row and "covers truth". Reading: sorted by adjusted p-value, not size; what the adjusted p-value is (Benjamini-Hochberg, false discovery rate, plain); note [2]'s condition |
| When one practice leads to another (the point of the page) | `chain`, reading | refit with `adjust_for_other_candidates=False, covariates=W + ["transition_navigation"]` and print navigation's two rows with their truths (booking held at observed vs total), plus the follow-up row both ways. Reading: the default answers "change navigation while each patient's booking stays as it was", which leaves out the visits navigators book; the second asks what offering navigation would do |
| Check the fit | `assessment`, reading | per candidate: smallest fitted probability of the practice, share below 0.05, effective sample size ratios; `ranking.assess()` attention list. Reading names the fitted treatment models and what they cannot see; home health has the thinnest overlap |
| What if a confounder is missing? | `sensitivity`, reading | `ranking.sensitivity.robustness_value()` per candidate (rv, rva) and `benchmark(covariates=["discharge_risk"])` per candidate for the practices with an effect (refit cell; slow tier); `omitted_confounding()` at the benchmarked strengths if the benchmark output supplies them. Reading follows the omitted-variable rules (side named, robustness value as a floor) |
| What we can and can't conclude | `interpret` | manager answer; conditions; that each row is its own causal question; one simulated draw |
| Go deeper | `go-deeper` | |
| How many false leads the adjustment lets through (lesson) | `multiplicity`, reading | prints the raw and adjusted p-values side by side for the two no-effect practices; the reading quotes the probe sweep (200 draws: share of draws with at least one no-effect practice at raw p < 0.05, and at adjusted p < 0.05; mean false discovery proportion) from `UNPRINTED_DECIMALS` with the probe as source. States that BH controls the expected share of false leads among the practices called significant, not the chance of any false lead, and that no registered study yet checks it for these related tests (X125) |
| Try to break the result | `refutation`, reading | `ranking.diagnostics.refute(tests=("placebo", "subset", "random_common_cause"))` at default R; print each candidate's statistic and verdict. Reading: `descriptive`, what each check can and cannot show |
| How we know the method works | `method-evidence` | table: each candidate's fit is a cross-fitted point-treatment TMLE of an ATE with a binary outcome; link the registered study pages that cover that fit (resolved at implementation against `docs/technical-reference/method-evidence/` and the validation grid); the gap: no study covers the BH adjustment over related fits (X125); the probe is the page's own simulation; link `validation-methods.md#variable-importance` |
| Where to go next | `where-next` | the user-guide page `variable-importance.md` (large runs, `keep_fits`, multi-level candidates, ratio estimands), `point-treatment-tmle.ipynb`, `population-impact.ipynb` (controlled direct effect, the formal version of "booking held fixed"), the technical entry |

Code-cell rules followed: explicit seeds everywhere, logistic learners, `n_jobs=1` where accepted,
every number the prose quotes printed at its precision, plain labels on library words, `# For your
own data` comments on the outcome/candidates/covariates lines.

Callback `check(namespace)`: the truth dict equals `discharge_practices_truth()`; every default
row's interval covers its `adjusted` truth on this seed; navigation's default interval excludes
its total truth or not (pin whichever holds, as a relation on this draw); navigation's second-fit
interval covers the total truth; follow-up's two estimates (same parameter, different adjustment sets) differ by less than
one standard error; teach-back and home health adjusted
p-values > 0.05; the order of the printed table equals sort by adjusted p; probe numbers equal the
committed probe log. `check_refits`: every refutation verdict is `descriptive`; benchmark rows
present for the named candidates. `REFIT_CELLS` lists `sensitivity` and `refutation` (and any
reader of their names).

## 4. Tests

- `tests/unit/test_datasets_discharge_practices.py`: quadrature converged (40 vs 60 nodes below
  1e-10); each truth against a Monte Carlo draw of 400,000 rows within 4 MC standard errors
  (potential outcomes drawn from the structural equations, so the check is independent of the
  quadrature code); the identity `adjusted == second-fit parameter` for the four non-navigation
  candidates; mutation controls: a truth computed with navigation's booking law ignoring
  navigation (would make total == adjusted) fails the Monte Carlo check; a total computed with the
  booking held at its marginal law fails; zero effects of teach-back and home health are exact
  (nonzero witness: their truths are exactly 0 while the naive differences in a large draw are
  not, so a generator that leaked them into Y would be caught by the MC check of a deliberately
  nonzero coefficient copy). Backend argument: pandas and polars columns identical.
- Notebook tests: `pytest tests/unit/test_documentation_runtime.py -k ranking-exposures` with and
  without `-m slow`; `test_the_derived_refit_cells_are_the_reviewed_ones`; link test.
- `tests/unit/test_docs_map.py` (new module joins an area); prose ledger.

## 5. Studies

None: no estimator changes. The probe is a page check, not a registered study, and the page says
so. The FDR claim stays unchecked pending X125, and the page says so.

## 6. Plots and assessment

No new estimator, engine or target. The page draws `plotting.overlap(ranking.fits[c])` for
home-health referral only if the reading needs it (it pairs with printed values); otherwise no
figure. No sweep kinds or plot-matrix entries.

## 7. Docs

- `docs/examples/index.md`: a row in "Find the example for your problem" (situation: several
  candidate treatments, you want to know which matter; mistake: holding the other candidates fixed
  removes the part of an effect that runs through another candidate, and a simple comparison
  confuses who got a practice with what it did); a row in "The methods behind each example"; the
  toctree under "One treatment, other designs"; counts "Twenty-one ... twenty-second" become
  twenty-two / twenty-third; "The health program" paragraph unchanged unless the page's outcome
  needs a mention (it is already listed).
- `docs/user-guide/variable-importance.md`: one link to the tutorial.
- `docs/api/datasets.md`: the generator paragraph and autosummary entries.
- `docs/development/example-notebooks.md` "Worked examples by method family": no family row
  exists for variable importance (it is not in the implementation matrix); add none unless the
  docs-impact check or the implementation matrix says otherwise.
- `tests/docs_map.py`: the new datasets module in the datasets area, `see=` the notebook.
- `docs/roadmap.md`: none (X122 is a docs row without a public roadmap item per part); check with
  `python -m tests.docs_impact`.
- `tests/prose-report.md` refreshed.

## 8. Order

Generator and its tests; notebook draft and execution; callback; probe; readings; reader review
(mechanical report, answer key + claim ledger (new page: ledger lists the page's claims), persona
round(s) with fresh reviewers, accuracy review); docs index and links; `nox -s docs`;
`python -m tests.docs_impact`; PR when fewer than 4 cleverly-tmle PRs have CI running.

Conflicts: other X122 parts (c), (e) and X121 threads may also edit `docs/examples/index.md`;
each adds its own row and toctree line, so a later merge rebases cleanly or with a one-line fix.

## 9. Open questions

1. `variable_importance` accepts no `StudyProtocol`. Recommend: report to X123 (public API gap)
   through the coordinator; the page omits the protocol print rather than print one no result
   carries.
2. Stem: `ranking-exposures`. Recommend it (matches the user-guide title "Rank candidate
   exposures").
3. Toctree section: "One treatment, other designs" (each row is a point-treatment fit).
4. Should the main path also show `keep_fits=False`? Recommend no: the user guide covers it, and
   the budget is tight.
