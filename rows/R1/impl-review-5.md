# R1 implementation review 5: stage C6 and the two fix commits (fb91b299..945429b5)

**Verdict: merge after fixes.** No estimate, interval or stored number is wrong, and every point-path module the freeze-1 studies hash is untouched. The two majors are both in the docs: a page the plan requires is missing, and one paragraph states study evidence that does not exist yet. With these and the minors fixed, the next review can be a diff check rather than a full pass.

Counts: 0 blockers, 2 majors, 4 minors, 3 nits.

Method:
- I read `git diff fb91b299 945429b5` (0574aec7, 7316f44c, 945429b5) against plan rev 6 sections 6.1-6.6, 7, 8.1 and 8.2, and decisions D-C6-1..8.
- Tests ran in a detached worktree at 945429b5. `cleverly` imported from the worktree's `src`. The worktree has been removed.
  - `test_riesz_persistence.py` and `test_riesz_assessment.py`: 64 passed.
  - `test_riesz_assessment.py` and `test_plotting_result_matrix.py -k "riesz or weights"`: 262 passed, during mutation 1.
- Two source mutations ran. After each, the file was restored and its sha256 checked.
- I wrote four probes on the shared `_riesz_kinds` fits:
  - every plot and diagnostic on the four direct kinds;
  - the support notes of the analytic kinds;
  - two tampered round trips;
  - the riesz-tmle.md example, which prints `direct 1 innermost_first` as the page says.

## Verified, no finding

- **Result neutrality (8.2).** `git diff --stat eca484fd 945429b5 -- src/` touches none of the freeze-1 point-path modules:
  - not touched: `riesz/{dictionary,min_distance,direct,engine,targeting,nested}.py`, `estimators/_nuisance.py`, `fluctuation/`;
  - `riesz/result.py` gains a docstring change and an unused method only (nit 2);
  - `estimators/serialize.py` only calls the post-load check.

  The regimen changes in 945429b5 are result-neutral for every fit the catalog admits:
  - **`_followed_at` replaced by `masks.followed[:, t]`.** The value changes only inside `Component("treatment", ...)`. An analytic regimen representer is declared with `cumulative=`, so `alpha`, `alpha_star`, `omega_observed` and `omega_plugin` all read the cumulative products (`representers.py:444-490`). The components feed only the report's `components` names, and persistence does not multiply them for analytic regimen fits (`composed_from_components=False`).
  - **The R-X4/R-L1 preflight.** It changes when the fit refuses (before any learner, not after the mechanism fit), and it refuses only repeated, survival or competing panels, which the catalog already refuses on the study route.
  - **The planned-fit row and the warning.** The new planned-fit row is preview only. 0574aec7 adds a warning and changes no number.
- **Propensity readers (6.2, 6.3).** On `direct-ate`, `direct-mar`, `direct-mtp` and `direct-contrast`:
  - each of these refuses with `DIRECT_NO_PROPENSITY` (`api_redirection`): `plotting.overlap`, `diagnostics.support()` (the positivity report), and `node_weights` on the regimen fit;
  - `calibration` draws the regression only;
  - `nuisance_models()` has no treatment, censoring or missingness row, and its text names no propensity;
  - the direct regimen balance refuses with `DIRECT_REGIMEN_BALANCE` (R2);
  - `bootstrap` refuses with R-O1 on every Riesz fit.

  The texts match 6.2 and 6.3. The analytic regimen reads its mechanism (`test_an_analytic_regimen_reads_its_mechanism`). Point plasmode fits its own treatment model, as a simulation design, and never reads the fit's placeholder mechanism.
- **`plotting.weights`.**
  - It draws `|omega_observed|` on `R_j ∩ {omega != 0}` for each member and stage, with the stage numbered from the outermost (`paper_index`).
  - The boxes are the 1%/25%/50%/75%/99% quantiles that the note states.
  - The Kish ESS is `(Σ w|ω|)² / Σ (w|ω|)²`, which is correct, and dropping the zero rows changes neither sum.
  - The mutation that removes `omega != 0` fails four tests (D-C6 record). The mutation that drops the data weight survives (minor 3).
- **Persistence round trip (T-PERSIST, T-PROV).**
  - All 7 point and 3 regimen kinds keep every stage array bit for bit, along with `psi`, the curve, `std_error`, the inference status and the cache keys.
  - On a loaded direct fit, the stored `DirectRepresenter` re-evaluates `alpha` and `alpha_star` exactly.
  - `Replayability.evaluate_stored_representer` is `False`, as plan 6.2 requires.
  - All 16 stage mutations, the storage mutation, the reorder mutation, the swapped-products mutation and the regimen-curve mutation are refused. The gap is the point curve (minor 1).
- **Doubly robust `nu²` and representer balance.**
  - `test_the_doubly_robust_nu2_is_the_longhand_of_the_stored_stages` recomputes `ν²` longhand and has a wrong-arm control.
  - Mutation 2 points the balance at the other arm's representer in `_representer_balance`. It fails `test_a_direct_fit_balances_its_arms_under_the_learned_representer` and `test_an_analytic_representer_balance_is_the_propensity_balance`.
- **Sweep and plot matrix (6.1).**
  - The sweep has 20 `riesz:*` kinds, and `UNSWEPT` is `{}`.
  - The plan's two missing kinds are set aside in D-C6-2 with a reason: a provided representer refuses at fit (R2), and a custom functional has no `estimate()` route.
  - The plot matrix has the 10 families of 6.1, and their `EXPECTED` cells follow 6.3: the withheld family refuses `influence`, the repeats family draws `repeats`, `bootstrap` gives R2/R-O1, and direct `overlap` refuses.
- **6.5 "partial" (D-C6-6).** `RepresenterRow` reports:
  - the stage score and its convergence;
  - tails, the 99th percentile, the ESS share and leverage;
  - the three clipping shares, the outcome-scaler share among them;
  - for a direct fit: the held-out loss against the zero and cell-only baselines, the held-out balance, the dictionary kind and columns, the tuning, `c1`, `r`, `l(n)`, the active set and the solve status.

  What is left out is a tailored support reason. Until the study rows exist, direct fits read the generic "experimental, no validation study" reason, which is true. That is a gap, not a false claim, and it closes with the study rows.
- **Docs-impact waivers (first three read).**
  - `README.md` has no export list, so the waiver is true.
  - `cv-tmle.md`: the `riesz` slot defaults to `None`, and no CV-TMLE path reads it, so the waiver is true.
  - `longitudinal-tmle.md`: the LTMLE hook keeps identical numbers (T-PAR-L, reviews 3 and 4), so the waiver is true.
- **Project rules.**
  - No compatibility code: the post-load check reads the current format only.
  - The `ENGINE_PENDING` and `strategy_pending_refusal` records now name R2.
  - D-C6-8 is right that no committed manifest hashes a riesz module.
  - The new public functions carry numpydoc, apart from nit 3.

## Findings

### M1 (major): plan 7.1 pages missing, and riesz-tmle.md links to verdicts that do not exist

- **Where:**
  - `docs/technical-reference/riesz-tmle.md:219-221`;
  - `docs/technical-reference/natural-extension-verdicts.md` (no Riesz row);
  - `docs/architecture-invariants.md` (only lines 201 and 209 mention Riesz; the persistence paragraph at 465-469 does not mention the post-load check);
  - `docs/workflow.md` (nothing on persistence);
  - `docs/development/method-benchmarking.md` (rule 4 family list).
- **Failing input:** riesz-tmle.md:219-221 says "The finite c1 grid chosen by inner cross-validation and the column scaling are the steps the theorems do not state as printed; the natural-extension verdicts record them." `git grep -i riesz docs/technical-reference/natural-extension-verdicts.md` finds nothing.
- **What 7.1 requires and is missing:**
  - the verdicts for direct MTP and MAR stages, nested stage-wise direct learning, the weighted submodel, the dense-dictionary support condition, and the `c1` grid;
  - the new invariants: innermost-first storage, the row sets `A_j`/`R_j`, the `omega_plugin` construction, that direct fits fit no mechanism, and the post-load check in the persistence invariant;
  - the post-load check in `workflow.md:312-313`;
  - the rule-4 family in method-benchmarking.

  None of these depends on a study. Progress lists `architecture-invariants` as edited, but only line 209 changed. The verdicts are the theory record for the two extensions the page says the theorems do not cover (CLAUDE.md, "Theory and comparators"). The `evidence.md` instrument rows of 7.1 are also absent. If those are meant to wait for the studies, say so in progress. If not, add them; the exact-law and Gateaux instruments already exist.
- **Smallest fix:**
  - add the Riesz verdict rows;
  - add the invariants and the persistence sentence, worded as in 6.6;
  - add the `workflow.md` sentence and the rule-4 family;
  - either add the `evidence.md` rows or record them as study-gated.

### M2 (major): riesz-tmle.md states study evidence that does not exist yet

- **Where:** `docs/technical-reference/riesz-tmle.md:248-256`.
- **Failing input:** these sentences read as accomplished fact at 945429b5:
  - "The studies fitted correctly specified GLMs and `FLEX`, a cubic-spline sieve";
  - "Their correctly specified arms isolate the estimator, and the `FLEX` arm shows it in the rate regime with its nuisance error reported".

  No study has run or been registered (D-C6-7). The implementation-matrix row (`index.md`) and capabilities.md both say the registered studies are pending, so the reference page contradicts them. The `riesz-point`, ... list after "Supported means" is fine as the X129 label definition. The sentences that describe what the studies ran and showed are not.
- **Smallest fix:** until the results are merged, say that the four studies are drafted and not yet run, so every `riesz_tmle` estimate reads experimental. Restore the "fitted ... shows" sentences with the study links when the study records land (D-C6-7).

### m1 (minor): the point post-load check does not bind the stage records to the stored estimate or curve; the docs say it checks curves

- **Where:** `src/cleverly/riesz/persistence.py:276-289`; `riesz-tmle.md:237-239`; `roadmap-delivered.md:10` ("its stage scores and its curve").
- **Failing input:**
  - For point fits, `psi` is recomputed from the stages' own `targeted_plugin`. `mean(w (P* - psi)) = 0` holds by construction, so the curve-mean check equals the sum of the per-stage score checks already made.
  - A `direct-ate` result with `targeted_plugin` set to 0.9 loads without error.
  - So does a result with `estimates["ate"].psi + 1` and the influence curve tripled (probe 4).
  - Plan 6.6 asks for "the recomputed curve mean ... differs from the stored one". The regimen path does compare against the stored `influence_curve_scaled`.
- **Smallest fix:** for each point member, compare `np.average(targeted_plugin, w)` with the member's stored targeted mean (the fluctuation record or the estimate's arm `psi`), and compare `stack_curve` with the stored curve on the fluctuation scale. Add one tampered-estimate test.

  If that is not done, the docs must say "scores" and not "curves" for point fits. "Artifact tree" (riesz-tmle.md:237) should read "stage records" either way: `_walk` visits the stage tree only.

### m2 (minor): refusal and error texts on Riesz fits advise a tool that refuses them

The same pattern as the LTMLE no-follower message that C6 fixed.

- **Where:**
  - `src/cleverly/sensitivity/balance.py:622`;
  - `src/cleverly/longitudinal/estimator.py:3481`.
- **Failing input:**
  - `plotting.balance` and `covariate_balance` on `direct-mtp` say "Check the density ratio of the shift with diagnostics.support()", but `support()` refuses a direct fit with `DIRECT_NO_PROPENSITY`.
  - `plotting.curve` on a Riesz regimen fit (`direct-contrast`) says "Pass one outcome column per time point, outcome=[...], to estimate a cumulative risk", but that panel is refused with R-X4 since 945429b5.
- **Smallest fix:**
  - On a direct fit, point the balance message to `plotting.weights` / `representer_frame()`.
  - Drop the `outcome=[...]` advice when `fitted_method == "riesz_tmle"`.
  - Pin both texts in `test_plotting_result_matrix` or `test_riesz_assessment`.

### m3 (minor): the data weight in the Kish ESS and the tail rows has no witness

- **Where:** `src/cleverly/plotting/_riesz.py:76`; `tests/unit/_riesz_kinds.py` (no kind has non-uniform data weights).
- **Failing input (mutation 1):** `mass = used * weights[mask]` replaced by `mass = used`. All 262 Riesz assessment and plot-matrix tests still pass. With unit weights, the weighted and unweighted Kish sizes are equal. The test's comparison against `tails().ess_share` is blind for the same reason.
- **Smallest fix:** in `test_the_weights_plot_draws_each_stage_representer`, add one fit with non-uniform data weights, for example the analytic ATE with `weights=` (a point fit). Assert the longhand `(Σ w|ω|)²/Σ(w|ω|)²` and that it differs from the unweighted value.

### m4 (minor): riesz-tmle.md describes `ProvidedRepresenter` as if it fits

- **Where:** `docs/technical-reference/riesz-tmle.md:77-78`.
- **Failing input:** "A `ProvidedRepresenter` supplies one array per stage, aligned to the data by `row_index`, and `n_stages` counts them." A provided fit refuses with `strategy_pending_refusal` (`implementation_gap`, R2; D-C6-2, scope-and-refusals.md:968). `api/methods.md` says so, and this page does not.
- **Smallest fix:** add "; a fit with one is refused until R2 (`implementation_gap`)", linking the scope row.

### Nits

1. `docs/technical-reference/validation-methods.md:712`.
   - The family table says `truncation_curve` "runs for `tmle`, `collaborative_tmle`, `drtmle`, `riesz_tmle`". Every Riesz fit refuses it, as the section at line 741 says. Write "declared for `riesz_tmle`, which refuses it ([Riesz TMLE fits](#riesz-tmle-fits))".
   - Separately, plan 6.2 lists `support` as "supported" for direct fits and `positivity_report` as refused. In the code they are the same operation, and it refuses. The code is right; amend the plan table to match.
2. `src/cleverly/riesz/result.py:271`: `RieszResult._validate_loaded` is never called, because `serialize._read` calls `validate_loaded` directly. Remove it.
3. `src/cleverly/plotting/_riesz.py:318`: `fit_horizons` is a public name with a one-line docstring and no numpydoc sections. Make it private (`_fit_horizons`) or document it. The plan's `docs/api/riesz.md` became a section of `api/methods.md`. That is acceptable, but it is not recorded as a decision.

## Mutation controls run

| # | mutation | result |
| --- | --- | --- |
| 1 | `_riesz.stage_weights`: drop the data weight from the Kish mass | survived 262 tests (m3) |
| 2 | `balance._representer_balance`: read the other arm's representer | 2 failed (`test_a_direct_fit_balances_its_arms_under_the_learned_representer`, `test_an_analytic_representer_balance_is_the_propensity_balance`) |

Both files were restored, and `sha256sum -c` reported OK.

## Remediation (1ebf76f6)

| finding | fix |
| --- | --- |
| M1 | natural-extension-verdicts.md gains verdict and condition rows (av)-(az): MTP direct stage, MAR direct stage, nested stage-wise direct learning (R-D2 refused), weighted submodel (R-O4), dense-dictionary support condition. riesz-tmle.md now links (az). Plan 7.1 edits made: architecture-invariants.md (post-load paragraph; new "Riesz-representer stages" subsection: innermost-first storage, A_j/R_j, omega_plugin, DIRECT_NO_PROPENSITY), workflow.md load-check sentence, method-benchmarking.md rule 4 names `riesz_tmle`. evidence.md gains a riesz_tmle paragraph and an instrument table (test_riesz_exact, test_riesz_parity + test_riesz_longitudinal, test_riesz_persistence). Waiting for the studies: the per-(estimand, `riesz_tmle`) evidence-manifest rows (test_registry TestEvidenceManifest) and the method-evidence links, which need registry entries from r1-studies. |
| M2 | riesz-tmle.md: an analytic twin takes the shipped row (covariate point = tmle, weighted point = TMLE(target_weights=True), weighted regimen = LTMLE); "The four studies are drafted and have not run", every other configuration reads experimental until results are merged. |
| m1 | `persistence._check_point_estimates`: per draw and group, rebuilds the targeted fit from `targeted_observed`/`targeted_plugin` and calls `_estimates_for`; compares to the draw's psi, the reported estimate, and (one draw) the stored curve. A stage without a level is refused. Tamper tests: plugin set to 0.9 (4 kinds), draw psi, estimate, curve. riesz-tmle.md and roadmap-delivered now say estimates and curves are rebuilt from stage records. |
| m2 | `balance`: a direct continuous fit is pointed to `plotting.weights` and `representer_frame()`; LTMLE no-follower text drops `outcome=[...]` advice on a Riesz fit. Test `test_the_riesz_texts_advise_no_tool_that_refuses_the_fit`. |
| m3 | `test_the_effective_size_carries_the_data_weight`: weighted fit (weights 0.2-3.0), drawn ESS equals the longhand w|omega| Kish size, and differs from the unweighted one by > 1. |
| m4 | riesz-tmle.md: a fit with a ProvidedRepresenter is refused until R2 (implementation_gap), linked to scope and refusals. |
| nit 1 | The coverage table is generated from declarations; a sentence after it says riesz_tmle declares the family's operations and refuses some, `truncation_curve` among them. Plan 6.2 table to amend: support and positivity_report are one operation, refused on direct fits. |
| nit 2 | `RieszResult._validate_loaded` removed. |
| nit 3 | `fit_horizons` renamed `_fit_horizons`. Decision: the Riesz API stays a section of api/methods.md (no api/riesz.md). |

Remediation mutation controls (sha256 restore checked):

| # | mutation | result |
| --- | --- | --- |
| 3 | drop the `_check_point_estimates` call | 4 plugin-tamper tests and the estimate/curve tamper test fail |
| 4 | `_riesz.stage_weights`: drop the data weight (control 1 again) | the new ESS test fails |

## Verification of the fixes (1ebf76f6)

**Verdict: all closed; merge after one nit.** The fix commit closes M1, M2 and m1-m4, and no claim in the new doc text is false. The one new finding is a nit. No further review is needed.

Method:
- I read `git diff 945429b5 1ebf76f6`.
- Tests ran in a detached worktree at 1ebf76f6, which has since been removed:
  - `test_riesz_persistence.py`, `test_riesz_assessment.py` and `test_sweep_coverage.py` with `-n 2`: 81 passed.
  - One mutation (5, below), restored and checked by sha256.
  - One probe of a fit with two draws.

### M1 (closed)

`natural-extension-verdicts.md` now has the verdict rows (av)-(az) and their condition rows. I checked each claim in them against the source notes and the tests:

- **(av) and (aw).** They cite CNS (3.3), (3.6) and (3.7) and Balkus et al. §5.2 and §5.1. Both rows say the fit is experimental until its study is merged, which is true.
- **The test (aw) names.** "Taking the moment over the observed rows alone returns another function" is backed by `test_the_moment_over_every_row_returns_the_missing_outcome_representer` (`test_riesz_mar.py:545`).
- **(ax).** "Remark 1 … gives no estimator or rate" matches plan §0 and sources.md:30.
- **(az).** "the replication code chooses c1 once on the whole sample" matches sources-econometrica.md:145 and line 170. The six-value grid matches D20. `riesz-tmle.md:221` now points to part (az).

The other pages plan 7.1 asks for are now present:
- `architecture-invariants.md` has a post-load paragraph and a "Riesz-representer stages" subsection. Its statements on innermost-first storage, `R_j ⊆ A_j`, `omega_plugin` and `DIRECT_NO_PROPENSITY` all match the code.
- `workflow.md` has the load-check sentence.
- Rule 4 of `method-benchmarking.md` now names the Riesz family.
- `evidence.md` has a paragraph and an instrument table. Every behaviour the table credits to `test_riesz_exact.py` has a test:
  - two and three arms (line 183);
  - the shift members (line 259);
  - the flipped residual sign (line 153);
  - the flipped arm representer (line 160);
  - the observed-state plug-in (line 379);
  - one right nuisance (line 392).

The per-estimand manifest rows are recorded as waiting for study registration. That is a true reason.

### M2 (closed)

- "The studies fitted…" and "FLEX arm shows…" are gone.
- `riesz-tmle.md` now says the four studies are drafted and have not run.
- `git grep` over `docs/` and `README.md` finds the study slugs only in two kinds of text, neither of which claims a study has run:
  - the X129 label definition (`riesz-tmle.md:253-254`);
  - the "experimental until … merged" cells of (av)-(az).

### m1 (closed)

`_check_point_estimates` sets the stage records' `targeted_observed` and `targeted_plugin` into the draw's fluctuation and runs the estimator's own `_estimates_for`. It compares the result with the stored `repeat.psi` and, when there is one draw, with the stored influence curve. Each draw's stored `psi` is never derived from the stage arrays, so the check is not circular.

- A constant 0.9 plug-in is refused on four kinds.
- A changed draw `psi`, a changed reported estimate and a tripled influence curve are each refused.
- **Mutation 5** (`single = False`, which turns off the curve and reported-estimate comparisons) fails `test_a_stored_estimate_or_curve_the_stages_do_not_give_is_refused`.

### m2, m3, m4 and the nits (closed)

- **m2.** On a direct fit, the balance message now points to `plotting.weights` and `representer_frame()`. The curve message on a Riesz regimen fit points to `to_frame()`. A test pins both.
- **m3.** The new ESS test uses data weights from 0.2 to 3.0. Mutation 4, in the fixer's table, fails it.
- **m4.** `riesz-tmle.md` now states that a fit with a provided representer is refused until R2.
- **Nits 1-3.** All resolved as the remediation table says.

### New finding

**n1 (nit): on a point fit with two or more draws, the reported estimate is not tied to the stage records.**

- **Where:** `riesz/persistence.py` (`_check_point_estimates`, `if single:`); `architecture-invariants.md:476`.
- **Failing input:** on `direct-repeats`, `estimates[name].psi + 1` loads without error (probe 5). Each draw's `psi` is checked, but the aggregate over draws is not.
- **What the docs say:** `riesz-tmle.md` describes this exactly ("each draw's estimate and, with one draw, each influence curve"). The invariants page says only "point estimates that the stored stage arrays reproduce", which reads broader than the check.
- **Smallest fix:** either recompute the aggregate with the engine's draw-combining rule (`median_estimates`) and compare it, or say "each draw's estimate" on the invariants page.
