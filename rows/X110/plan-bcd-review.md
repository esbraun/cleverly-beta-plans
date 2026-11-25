# Review of X110 plan-bcd rev 1 (parts b, c, d)

**Verdict: amend then implement.** The split, the fence wiring, the inbound-link inventory and most
code facts check out. Three things need fixing before implementation starts. First, page 1 cannot
meet its word budget the way the plan intends, and the plan's fallback is now forbidden by the
guide. Second, the generated-outcome text overstates which readings a yes/no outcome gets. Third,
one deleted table has no owner paragraph that holds its claims.

Severity counts: **0 blockers, 3 majors, 13 minors, 5 nits.**

Reviewed at cleverly-tmle `origin/main` = `eb46f0800` (merge of #780, which holds `af1f7356` and
`8fb4499d`), in a scratch worktree at `/tmp/claude-0/review-bcd`. Python runs used
`PYTHONPATH=/tmp/claude-0/review-bcd/src /home/user/cleverly-tmle/.venv/bin/python`, so they ran
main's code. Scratch scripts are in `/tmp/claude-0/review-bcd-scratch/`.

Note on the base: main is not just the plan's branch head. `git diff --stat 8fb4499d eb46f080`
lists 26 files that main brought in on top of the branch: 20 notebooks, `docs/roadmap.md`,
`docs/roadmap-delivered.md`, `docs/development/writing-for-readers.md` and
`tests/unit/test_documentation_runtime.py`. `results-assessment.md` and `validation-methods.md` are
unchanged by those 26 files, so the plan's page line numbers stay valid with the +7 to +9 shift.
The roadmap and notebook line numbers do not (finding 4), and the guide gained a budget rule
(finding 1).

## Verified claims

| plan claim | check | result |
| --- | --- | --- |
| `_KNOWN_TESTS` has ten names, `refute.py:849-860` | `grep -n '_KNOWN_TESTS\s*=' -A14 src/cleverly/validation/refute.py` | 849-860, ten names, `future_treatment` last. Confirmed |
| `DEFAULT_TESTS` is placebo, random_common_cause, subset (`:194`); 400 generated draws (`:199`); 20 per default test; 100 for both bootstrap tests | `sed -n 185,215p refute.py`; `sed -n 6185,6197p refute.py` | Confirmed. `bootstrap_stability` takes `_DEFAULT_MEASUREMENT_REPLICATES` (100) at 6192-6193, which the `n_replicates` docstring omits (plan's X124 item is right) |
| `refute()` signature and arguments `:5629-5658` | `sed -n 5625,5830p refute.py` | 23 keywords as the plan lists. `subset_fraction=0.7`, `negative_control_floor=0.01`, `future_treatment_node=1`. The `dummy_outcome`/`simulated_outcome` annotations name only Gaussian and hazard types while the docstring names Bernoulli and bounded (plan's X124 item confirmed) |
| family-match refusal, `q_bounds` rule (`refute.py:2548, 2831, 2852-2866`) | `sed -n 2820,2875p refute.py` | Confirmed: Gaussian on a `q_bounds` fit refused; bounded without `q_bounds` refused; message "declare the process of the fit's family (Gaussian or bounded for a continuous outcome, Bernoulli for a binary one)" |
| outcome process classes at `outcome_processes.py:231,327,527,641,800,868` | `grep -n '^class ' outcome_processes.py` | 231 GaussianIndependent, 327 GaussianAdjustment, 527 Bernoulli, 641 Bounded, 800 LogisticHazard, 868 MultinomialHazard. Confirmed. Bounded: Beta law with mean `m` exactly; refuses an `m` outside (0, 1) |
| `gen.py` runs | `python /tmp/claude-0/plan-bcd/gen.py` (2.8 s) | Matches the plan line by line: binary default dummy FAIL with the family sentence; Bernoulli sim and dummy OK; Gaussian on `q_bounds` FAIL; bounded on `q_bounds` OK; bounded without FAIL; point `future_treatment` FAIL ("a point-treatment fit has none"); plasmode, bootstrap_stability (5 draws), NCO OK; budget 5 FAIL ("need at least 10 ... 400 is the calibrated minimum"); `planned_refits` table prints 20/20/20/400 |
| bands 0.20 SD, [0.85, 1.15], [0.88, 0.99]; `outcome_bands` must be exactly `EquivalenceBands` | `sed -n 269,292p _readings.py`; `sed -n 1812,1818p refute.py` | Confirmed. The rule checks `type(...) is EquivalenceBands`, so custom values of that type pass |
| `EmpiricalInclusionRule` needs 40 draws; stability needs at least 2 | `grep -A30 'class EmpiricalInclusionRule' refute.py`; `sed -n 3925,3935p refute.py` | `minimum_draws: int = 40`; "a spread needs at least 2". Confirmed |
| `marginal_bounds` is `execution="refit"`, `cost="moderate"` (`assessment.py:5681-5702`) | `sed -n 5678,5705p assessment.py` | Confirmed, with the comment "fits quantile and tail regressions on the fit's folds; the estimator is not refitted" |
| `_cost_refusal` rule (`assessment.py:3459-3464`) | `sed -n 3450,3478p assessment.py` | `summarize` always; `retarget` with the flag or `cost == "cheap"`; `refit` needs `include_refits`. Confirmed |
| `caps.py`: `assess()` prints "worst-case bounds: not run by default because it refits the models" | `python /tmp/claude-0/plan-bcd/caps.py` (2.2 s) | Output line 61: `worst-case bounds  not run by default because it refits the models`; row `marginal_bounds exec=refit cost=moderate`. Confirmed. The E-value row reads `exec=summarize cost=cheap` |
| `refute` defers even with one eligible parameter | `refdefer.py` (CounterfactualMean(treatment=1) and ATT fits) | `refute False deferred refute answers for one estimand; choose an explicit estimand from ['ey1']`; `omitted_confounding True passed`. Confirmed, and the owner table at `validation-methods.md:767-775` states it |
| E-value is `refit` when it needs one more outcome regression (`assessment.py:6501-6504`) | `sed -n 6490,6510p assessment.py` | Confirmed (`"response_sd" in selected.features`) |
| `_FIT_WIDE_RULES` has 19 entries (`_simulated_confounding_request.py:547-567`) | `sed -n 545,570p` | 19 names. Owner: 6 in prose + 13 table rows (`validation-methods.md:2219-2248`). Confirmed |
| `CoverageStudy` runs in about a second (`cov3.py`) | `time python /tmp/claude-0/plan-bcd/cov3.py` | 3.0 s wall. Prints truth 1.0000, bias -0.0057, SE ratio 1.188, coverage 0.960, and "Coverage is not below 95% by more than Monte Carlo error, and the bias is within Monte Carlo error of zero." `e.support` is `supported` |
| three numbers and the verdict rule | `sed -n 290,500p simulation.py`; `sed -n 580,615p simulation.py` | `coverage`, `bias`, `root_n_bias`, `se_ratio` as cited. `verdict()` checks undercoverage beyond 3 MC SEs and bias beyond 3 bias SEs. `summary(detail="full")` adds root-n bias. `EstimandSummary.support` is "experimental" when any replicate was. Confirmed |
| owner coverage paragraph holds the three numbers and retained failures | `sed -n 4108,4130p validation-methods.md` | Confirmed (coverage, root-n bias, SE ratio; `ReplicationFailure` retained) |
| page total 11,293 main-path words | `wc.py 1-1535` (uses the render script's own `word_count` and `prose_text`) | 11,293. Confirmed |
| `myst_heading_anchors = 3` | `grep -n myst_heading_anchors docs/conf.py` | `61:myst_heading_anchors = 3`. Confirmed |
| `PRELUDES` and the two registry tests | `sed -n 290,320p`, `grep -n 'def test_every_documented_example_is_registered\|def test_the_registry_names_real_documents'` | 380 and 425. Confirmed. The dict is grouped (empty preludes first), not alphabetical (nit 21) |
| prose ledger: four rows for the page; id hashes path + rule + sentence | `grep results-assessment tests/prose-report.md`; `sed -n 255,283p tests/prose.py` | Rows `4586d45d82ae`, `d696963a974b`, `d7f35b43edee`, `e5e01d105588`. Hash includes `self.file`. Confirmed |
| inbound link inventory | `grep -rnoE 'results-assessment\.md(#[a-z0-9-]+)?' docs README.md src tests scripts \| awk -F: '{print $NF}' \| sort \| uniq -c` | 14 bare, 17 `#reading-a-summary`, 7 `#sensitivity-analysis`, 3 `#read-the-support-label`, 3 `#persistence-and-replayability`, 1 each `#clusters`, `#confidence-intervals-...`, `#run-the-assessment-battery`. Every file the plan lists is there and no file is missing. The count of notebooks with `#reading-a-summary` is 17, not 16 (finding 4) |
| intra-page links survive | `grep -noE '\]\([^)]*\)' results-assessment.md \| grep -v http` | The only `(#...)` links (lines 36, 94, 133, 318, 346) all stay on page 1. Confirmed |
| no `src/`, `scripts/`, `README.md` hit; `docs/README.md` names no user-guide page | the same grep; `grep -n 'user-guide' docs/README.md` | Confirmed |
| X110 is the last open part set | `rows/X110/scope.md`; `docs/roadmap.md:691-702` | Parts (a) to (d) only. UG-22 is X111 (c) (`rows/X111/scope.md:19`). (a) merged at `eb46f080`. Removing X110 in this PR is correct |

## Findings

### 1. Major: page 1 cannot reach 2,000 main-path words as planned, and the fallback breaks the guide

Evidence. Section 2 estimates page 1 at about 2,100 using 974 words for the CI section. At main the
CI section measures 1,058 (`wc.py 76-190`). Measured at main, the main path is about 2,205 words:
title and lead about 45, plus Reading a summary 455 (`1-75`), plus CI 1,058, plus support label
203 (`255-273`) and 90 (`284-292`), plus part (d) about 250, plus Save and load 109
(`1457-1467+1526-1535`). The two trims the plan names are the derived-kinds sentences (about 70)
and the plotting paragraph (60, `70-74`). They bring it to about 2,075, which is still over. Open
question 3 then proposes a `BUDGETS` entry. Main's merge added this rule to
`writing-for-readers.md` (the mechanical-report table): "A page over budget is trimmed, and a new
check or analysis goes after 'Go deeper'; the budget is not raised for it." Part (d) is exactly a
new check.

Remediation. Put `## Check your own configuration` as the first section under page 1's
`## Go deeper`. That keeps the decision "part (d) on page 1" and follows the guide. Without (d) the
main path is about 1,960. Add the trims, and also move the cloudpickle paragraph into Save and load
(finding 7, +78): the result is about 1,910. Drop the `BUDGETS` fallback from open question 3. If
(d) must stay on the main path, move `### Bands that cover several estimates at once` (317 words,
no inbound anchor) under Go deeper instead. Re-measure with `render_for_reader_review.py` before the
persona round.

### 2. Major: the generated-outcome text says every test reads three numbers; a yes/no outcome usually reads bias only

Evidence. Section 5.2 says "Each reads three numbers against the true value: bias, the ratio ...,
and interval coverage". The fit table's "what prints" column offers only "bias only on a fit that
reports no interval". The owner says otherwise. Its targets table (`validation-methods.md:3282-3299`)
gives "three readings when `m(v, W) - m(r, W)` is constant over the rows; else bias only", and adds
"A logit link with a nonzero effect does not [have a constant contrast]. The plasmode reads all
three readings for every target." The verdict table (`:3829`) prints the SE-ratio and coverage
bands only "where the covariate part of the influence curve is zero".

I ran a binary ATE fit with `BernoulliAdjustmentOutcome(effect=0.5)`, which is the default logit
link (`/tmp/claude-0/review-bcd-scratch/bern.py`). Its report has one reading row,
`simulated outcome std. bias -0.053`. The same fit with `link="identity", effect=0.1` prints three
rows (std. bias, SE ratio, coverage). So the answer to page 4's proposed Q7, "declare
`BernoulliAdjustmentOutcome`", leads to a bias-only check with its defaults. The same rule cuts a
longitudinal `simulated_outcome` level to bias only (`:3626-3630`).

Remediation. Under "Which outcome to declare", add one sentence in the reader's words: the held-data
test reads the standard error and coverage only when the effect you declare is the same for every
row. That holds for the Gaussian process and for `link="identity"`. A logit Bernoulli or bounded
process with a nonzero effect reads bias only. For all three readings on a yes/no outcome, declare
`link="identity"` (keeping the mean inside 0 and 1) or run `plasmode`. In the "which fits" table,
change "what prints" to name both causes of bias-only: an effect that varies across rows, and a fit
that reports no interval. Put the owner link in the same paragraph. Add this to page 4's answer key
for Q7.

### 3. Major: the four-row "defers on another argument" table is deleted against an owner that does not hold it

Evidence. Section 2, page 2, row "558-568, 579-584 (af) ... DL", sends both the default-estimand
table and the four-row deferral table (main `:584-593`: `refute`/`tests`,
`truncation_curve`/`mechanism`, `benchmark`/`covariates`, `simulated_confounding`/`estimand`) to "the
status contract". The status contract (`validation-methods.md:682-812`) holds the default-estimand
table (`:751-761`) and the eligible-parameter table. It holds no argument-deferral table and does not
state "defers when the call refuses the default value and another value runs; `unavailable` when
none runs". The cases are scattered or missing. Truncation is at `:242`. Refute/`tests` is at
`:3911-3916` and `:3515`. Benchmark has only the "every covariate" refusal at `:1286`, not "always
defers, because the call needs the argument". For `simulated_confounding` the owner states only the
default-estimand gate (`:785-786`), not "the call refuses the default estimand and another runs".
That is a claim lost by the link, which the plan's own section 7 forbids.

Remediation. Keep the four-row table on page 2: it is a genuine comparison table, about 110 words,
and can sit under Go deeper next to "Rows that did not run". Alternatively, route a status-contract
addition to X115 and keep the table until that lands. Record the choice in the claim ledger.

### 4. Minor: the plan's base and several line references are stale after the merge

Evidence. The plan rebases on branch `af1f7356`/`8fb4499d`, but main is `eb46f080` with 26 more
files. Roadmap: X110 is index row `:91` and section `:691-702` at main, not `:92` and `:719-732`;
X111's dependency cell is `:92`. Notebook links: `collaborative-tmle.ipynb:935`,
`msm-projections.ipynb:903`, `point-treatment-tmle.ipynb:890`, `twins-causal-inference.ipynb:1192`
and `:1737`, `plots.ipynb:1363`. The plan has 938, 905, 892, 1206, 1754 and 1358. Seventeen
notebooks link `#reading-a-summary`, not sixteen.

Remediation. Set the base to `origin/main` `eb46f080` and refresh these references. The
locate-by-heading instruction already covers the page itself.

### 5. Minor: `summarize_replications` is in scope (d) and absent from section 6

Evidence. `scope.md` (d) says "`CoverageStudy` and `summarize_replications`". It is public
(`cleverly/validation/__init__.py:52,100`) and takes `ReplicationRecord`s (`simulation.py:77-135`).
Section 6 never names it.

Remediation. Add one sentence: a reader who runs their own loop of fits can summarize the records
with `summarize_replications`, which gives the same three numbers. Or record in the plan why it is
left to the API page.

### 6. Minor: the `CoverageStudy` route gap is routed to X123, which is delivered

Evidence. Section 9 row "X123 | CoverageStudy reaches only the engine route", and section 6 item 7
"(X123 item 1)". `docs/roadmap-delivered.md` lists X123 as delivered, `docs/roadmap.md` has no X123
section, and there is no `rows/X123/`.

Remediation. Send the gap to the coordinator as a candidate new item, or file it under X124 if it is
only a docstring note. Remove "(X123 item 1)" from the page text plan.

### 7. Minor: the cloudpickle paragraph would land under "Limit the memory"

Evidence. Section 2 moves "1490-1515 (af)" verbatim as `### Limit the memory of saved answers`.
That range ends with the cloudpickle paragraph (main `:1519-1524`): lambdas, closures and notebook
objects are saved by value, and "a by-value object loads only under the Python minor version that
saved it". That is a save/load fact and pairs with the trust and version warnings the plan puts in
Save and load.

Remediation. Move `:1519-1524` into `## Save and load a result`. It is 78 words; finding 1's budget
arithmetic already includes it.

### 8. Minor: the planted-confounder example's seed would contradict the paragraph beside it

Evidence. Section 3 changes the grid fence's `ate_result` to `plugin_fit` (fitted with
`random_state=1`, main `:965`). It keeps `random_state=21` in the `simulated_confounding` call (main
`:1072`). The plan keeps "Pass the seed of the original fit, or pass no `random_state` at all"
(main `:1099-1102`) as the one replay rule a reader acts on.

Remediation. Change the call to `random_state=1`, or drop the argument.

### 9. Minor: the "which outcome" and "which fits" tables miss three owner facts

Evidence.
(a) A cross-fitted continuous fit must declare `q_bounds` (`estimators/tmle.py:4337-4345`). The row
"continuous, `q_bounds=None` → Gaussian (the default)" therefore applies only to an in-sample fit. A
reader with a default cross-fitted fit is in the bounded row.
(b) The longitudinal plasmode runs on survival and competing-risk panels
(`validation-methods.md:3551`, `:3592-3596`; `_longitudinal_plasmode.py:12-13`). The table offers
the plasmode only "on an end-of-study panel".
(c) Over time, `simulated_outcome` is refused on a dynamic, MTP, stochastic or incremental policy
(`:3626`).

Remediation. Label the first row "continuous, fitted in sample (no `q_bounds`)" and the second
"continuous with `q_bounds` (every cross-fitted continuous fit)". Add the plasmode to the
survival row. Add "a policy that is not static: `dummy_outcome` only" to the over-time row, or say
it in the paragraph that links the refusal table.

### 10. Minor: claim-ledger gaps beyond finding 3

Evidence. Several claims set to "delete and link" have only partial owner text:
- "Longitudinal operations without a published derivation are reported unavailable rather than
  borrowing point-treatment formulas" (main `:1453-1455`). It is routed to 5.1, but no 5.1 item
  carries it.
- The structural-error examples (`:611-613`: unknown refute test, malformed `benchmark`, empty
  `covariates`, an indicator column, an unknown covariate). The owner says only "Structural errors
  still propagate" (`:743`, `:810`).
- "A row that your request refuses ... records your arguments with the signature defaults filled
  in" (`:602-605`).
- "Do not replace an intervention-specific report with the generic positivity function"
  (`:545-546`). The owner (`:74-130`) does not say it.

Remediation. Give each a fate in the ledger: kept in a sentence, routed to X115, or dropped as
redundant with a reason.

### 11. Minor: deleting the latent construction leaves "the treatment flip" undefined

Evidence. Section 2, page 3, deletes main `:1104-1106` ("flips the treatment in the upper latent
tail", "a Gaussian outcome subtracts..."). It keeps `:1353` "On a binary fit, the treatment flip is
non-differential misclassification" and the zero-strength column readings, which assume that
construction.

Remediation. Keep one plain sentence before the reading rules: the surface draws one hidden value
per row; on a yes/no treatment it switches the treatment of the rows with the highest values, and
on a continuous outcome it subtracts the outcome strength times that value. Link the owner
(`:1624-1630`).

### 12. Minor: the stop-count replacement borrows an inexact owner claim

Evidence. The replacement sentence says the stress surface "lists every boundary in order".
Section 9 already records that the owner's order sentence (`:2220-2232`) misplaces
`learned_rule_comparators`, which runs 8th in code (`_simulated_confounding_request.py:554`).

Remediation. Write "lists every boundary" without "in order" until X115 fixes the owner.

### 13. Minor: part (d) should say what 50 draws can show, and what the truth must be

Evidence. The fence uses `n_replicates=50`. The Monte Carlo standard error of coverage near 0.95 at
50 draws is sqrt(0.95 × 0.05 / 50) ≈ 0.031, so 50 draws cannot separate 92% from 95%. The owner also
warns that "A coverage study is evidence only if the number it calls the truth is the number an
adjusted fit estimates" (`validation-methods.md:4157-4160`).

Remediation. Add to item 4: 50 draws keep the example fast, and an analysis needs several hundred.
The truth your simulator returns must be the effect your fit targets, on the same population.

### 14. Minor: the dropped strata example is the only place the docs select an alias by its key fields

Evidence. `grep -rln 'key.stratum\|\.stratum ==' docs` matches only `results-assessment.md` (main
`:1287-1289`). Open question 4 deletes that fence.

Remediation. Keep the idiom in the "Other fits" strata row, or in Result structure next to
`result.parameter_keys`:
`next(a for a, k in result.parameter_keys.items() if k.stratum == ("high",))`.
The policy and PAR fences can go, as recommended. Regime and ATT surfaces still appear in
`interventions.ipynb` and `twins-causal-inference.ipynb`.

### 15. Minor: the plasmode is described as "a process built from your rows"

Evidence. Section 6 item 6 says "a process built from your rows". The plasmode resamples
covariates and draws treatment from a model fitted to the data, but it draws the outcome from the
declared `simulated_outcome` process (`refute.py:57-61`; owner `:3024`).

Remediation. Say what each part is: covariates resampled from your rows, treatment from a model
fitted to them, and an outcome you declare. The same applies to 5.2's plasmode bullet.

### 16. Minor: workflow.md:256's link points at the wrong new page

Evidence. The sentence is about `assess(include_refits=True, arguments=..., random_state=...)`
(`docs/workflow.md:252-256`). In the plan that material lands on `assessment.md` ("What runs by
default and what needs a flag"), not on `sensitivity.md`.

Remediation. Link `user-guide/assessment.md`.

### 17. Nit: the stated reason for the continuous-dose imports is wrong

Section 3 says the fence needs imports "because the fences it leaned on are gone". `CausalStudy`,
`PointTreatment` and both learners still come from the plug-in fence (main `:949-952`), and
`ConfounderStrengthGrid` from the grid fence (`:1063`), both on page 3. The prelude also binds
them. Adding the imports is still good for a copyable example; just fix the reason.

### 18. Nit: placebo and random-common-cause wording in 5.2

The placebo refits average the no-effect value: 0 for a difference, 1 for a ratio (read on the log
scale). `random_common_cause` prints no pass or fail on any fit (owner verdict table, last row,
`:3837`). Say both.

### 19. Nit: wrong citation in 5.1 item 4

5.1 item 4 cites `assessment.py:848` for the longitudinal truncation curve. Line 848 is the
continuous-time survival row; the longitudinal row is `:630-640`. The guarded DR-TMLE case is
described in `_cost_refusal`'s docstring (`:3452-3457`).

### 20. Nit: notebook budget margins are thin

The notebooks the plan edits measure 1,972 to 1,975 of 2,000 main-path words (twins 1,974,
collaborative 1,975, msm 1,972, point-treatment 1,973; `measure()` from the render script). The
twins edit at `:1737` adds about six words. Add `twins-causal-inference` to check 1's `-k`, so
`test_every_notebook_passes_the_gated_reader_measures` (new on main) runs on it.

### 21. Nit: PRELUDES is not alphabetical

`PRELUDES` lists the empty preludes first. Put `refutation.md: ""` with the empty ones and the two
`_RESULT` pages beside `results-assessment.md`; any order passes.

## Fence wiring (task item 5)

Every move in section 3 is correct at main, except the seed in finding 8.
- Page 1 order: summary-as-data, bootstrap (`study` from the prelude), save/load, (d), then under
  Go deeper result structure (binds `names`), contrast and ratio (use `names` and `result`). The
  (d) fence binds no prelude name if it is named `coverage`.
- Page 2: the group-load fence uses `support` from the diagnostics fence (main `:385`). The two
  balance fences rebind `study`, `frame` and `regimes`, but not `support` or `result`, so it still
  works.
- Page 3: `plugin_fit` is bound before the benchmark, marginal and grid fences.
- Page 4: self-contained from fence 1.
- `Shrink` rewrites only a keyword `n=` on `make_*` calls (`test_documentation_runtime.py:35-39`), so
  neither `make_linear_ate(1000, seed=1)` nor `CoverageStudy(n=300)` is shrunk. Both run in seconds:
  `cov3.py` took 3.0 s.

## Open questions (task item 8)

1. Keep `results-assessment.md`: yes (decided). There are 17 notebook anchors and 6 page anchors.
2. `assessment.md`, "Check a fitted result", keeping `## Run the assessment battery`: yes.
3. Word budget: do not add a `BUDGETS` entry. The guide now forbids raising the budget for a new
   check. Put part (d) first under page 1's Go deeper (finding 1).
4. Planted-confounder examples: delete the policy, PAR and strata fences, but keep the
   `parameter_keys` selection idiom (finding 14).
5. Quiz on a guide page: agree.
6. Part (d) on page 1: yes, under Go deeper (finding 1), with the pointer from the plasmode
   paragraph.
7. Roadmap: (a) merged in `eb46f080`, and the scope leaves nothing else to X110 (UG-22 is X111 (c);
   the `inference.md:525` floor sentence is X115's). So this PR removes X110: index row `:91` and
   section `:691-702`. Change X111's dependency cell (`:92`) to "none". Add a
   `roadmap-delivered.md` row linking the last commit that holds the X110 section.

## Inventory, toctree and tests (task items 3 and 4)

- The link inventory is complete (see the verified-claims row). Nothing in `README.md`, `src/` or
  `scripts/` refers to the page.
- `docs/README.md` needs no change.
- `docs/api/index.md` and `docs/api/results-assessment.md` need no change.
- The toctree edit in `docs/user-guide/index.md` (`:20-34`) is the right place.
- `test_assessment_contract.py:2250` names the page in a docstring. The generalized NaturalCourseMean
  sentence must keep "the others still run" for that docstring to stay true.
- The only prose-ledger rows on edited files are the four on the page itself and one on
  `plots.ipynb` (`436cbd83bff3`, a different sentence from the one edited). Copy the two moved
  reasons by hand, as the plan says.
