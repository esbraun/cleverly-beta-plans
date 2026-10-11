Correct the DR-TMLE inference claim when one nuisance is wrong (RM40a)

## What this changes

The DR-TMLE contract said the interval stays valid when only one of the two nuisances is
consistent. Theorem 1 of Benkeser et al. (2017) does not give that. Two of its remainder terms,
`R_{3,n}` (Appendix A) and `R̃_{5,n}` (Appendix B), condition on the pair (estimated nuisance,
true nuisance). Each is exactly linear in the error of the consistent nuisance, not a product of
two errors. Read `docs/technical-reference/dr-tmle/theorem.md`, "The conditioning terms are linear
in one error", first.

This PR corrects the claim and adds no new behavior apart from one lifted refusal. The status stays
`influence_curve` on every route (decision Q2): a fit cannot tell which case it is in, and the
interval is valid when both nuisances are consistent. Point double robustness is unchanged.

| change | where |
| --- | --- |
| the exact identities, the vanishing conditions (H1, H2, both consistent, negligible bias), the case table, the routes table, the projection derivation (parametric mechanism gives a conservative interval), the bivariate note and the release claim | `dr-tmle/theorem.md` |
| `R̃_{5,n}`, `R̃_{6,n}` printed with `(Q̄_0 − Q̄_n)` as published; `Q̄_{0n,r}` conditions on `A = 1`; "illustrative, not necessary" replaced by "sufficient conditions" | `dr-tmle/theorem.md` |
| the randomized missing-outcome contract: the equation (21) proof step, a three-row table by observation mechanism, and the base-result and conditions rows | `dr-tmle/theorem.md` |
| the composite base result: valid under the theorem's score and remainder conditions, with the one-wrong limits applied to `(W, C_a, C_a Y)` | `dr-tmle/theorem.md` |
| every DR-TMLE claim site of plan sections 1.1, 1.2 and 1.3 | `dr-tmle/index.md`, `nuisance-conditions.md`, `diagnostics.md`, `supported-estimands.md`, `validation-programme.md`, `point-treatment-tmle.md`, `evidence.md`, `scope-and-refusals.md` |
| the H1 and exact-table limits; grid counts updated | six method-evidence pages, `validation-grid.md` |
| source defects with locators read first-hand | `docs/references.md` |
| docstrings and the `score_check` runtime sentence | `estimators/drtmle.py`, `estimators/reduced.py`, `fluctuation/reduced.py`, `inference/influence.py`, `methods.py`, `validation/score.py` |
| markdown cells only (outside the gated notebook digest; nothing re-executed) | `dr-tmle.ipynb` cells 0, 1, 10, 16, 22, 25, 29, 31, 32; routing sentences in `point-treatment-tmle.ipynb`, `collaborative-tmle.ipynb`, `cross-fitting.ipynb` |
| RM40 at 0.2, tier a, with the acceptance split; parts (a) to (f) and the RM40a half of (g) marked delivered; (h), (i) open for RM40b. F5 wording and step 4 | `docs/roadmap.md` |
| the X15 refusal of `n_bootstrap=` on the declared randomized missing-outcome route is lifted | `data/known_mechanism.py`, `estimators/drtmle.py`, `tests/unit/test_drtmle_missing.py`, `scope-and-refusals.md` |

## The bootstrap refusal

X15 refused `n_bootstrap=` for a guarded `DRTMLE` with `delta=` on declared data. Its stated reason
(the constant's comment, the refusal text, and the PR #276 body) is generic: the observation
mechanism is estimated, so the remainder is linear in its error, and a full-refit bootstrap
resamples the same estimator. That holds equally on the route with an estimated `g_A`, which
#276 itself left admitted and called "the same gap ... RM40a scope". No reason specific to the
declared-`g_A` route applies. Under decision Q2 the analytic interval keeps its status on every
route, and the bootstrap rests on the same remainder, so both stay available with the corrected
claim. The refusal constant, its call site and its taxonomy clause are removed. The test is
replaced by `test_bootstrapping_the_randomized_route_on_declared_data_is_admitted` (two and three
arms), which keeps the `_FailIfFit` witness and asserts `n_failed == 0`, the declared mechanism
and the `randomized_missing_outcome` route. The theorem page's known-mechanism table states the
limit for `n_bootstrap=`.

## Source readings (steps 0 and 0c)

| source | read | finding |
| --- | --- | --- |
| Benkeser et al. (2017), PMC5793673, Appendix A | formula images M378 to M398 and M404 to M410, fetched anonymously from the PMC CDN | (A1) is the outcome branch. `R_{3n}`, `R_{4n}`, `M_{1n}` and the rate list match `theorem.md`. The definition of `Q̄_{0n,r}` omits `A = 1` ("some abuse of notation"); the first equality of the preceding display needs it, so the theorem page prints it. (A2) gives the bivariate mirror `R_{5n} = −P_0{(g_{0n,r} − g_{0,r})/g (Q̄_n − Q̄_0)}`, `g_{0n,r} = E[A | Q̄_n, Q̄_0, g]` |
| same, Appendix B | images M424 to M436 | `R̃_{5n}` and `R̃_{6n}` both carry `(Q̄_0 − Q̄_n)` |
| same, Section 3.2 (after Step 8) and Section 6 | text | "Thus, valid statistical inference is preserved when one nuisance parameter is inconsistently estimated"; "it is possible to theoretically guarantee doubly robust inference under mild conditions" |
| Díaz & van der Laan (2017), arXiv v1 | Appendix A.1, eqs. (14) to (21), Lemma 1, Lemma 2, Theorem 2, Condition 3 | confirmed: `ê_0` conditions on `(g_1, ĝ)` and `e_0` on `g_1`; page 28 calls (21) `O_P(‖ĝ − g_0‖²)`. Pages from the printed footers: eqs. (14) to (19) p. 26, (20) and (21) p. 27, the bound p. 28, Lemma 1 p. 29, Lemma 2 p. 30 |
| WP 356 | not read | the entry now says RM40 did not read it |

Because Sections 3.2 and 6 state the one-wrong claim, the Benkeser et al. entry records a **source
defect** with those quotations (the plan's rule for "defect" rather than "limitation"). The Díaz
and van der Laan entry records the eq. (21) step as a source defect, with the page locators added
to its table.

**Naming decision.** The source title "Doubly-robust inference" stays as a name: the
`references.md` section heading, `technical-reference/index.md:35` and the `drtmle.py` title line.
Every claim of one-wrong validity changes. The class summary line now reads "TMLE with the
doubly-robust inference corrections".

## Consumers of a DR-TMLE interval (audit item 4)

| site | finding |
| --- | --- |
| `validation-methods.md`, truncation-curve and retarget sections (`:222-226`, `:355`) | no claim: mechanics only |
| `validation-methods.md:789` (omitted-variable refusal row) | no claim: a refusal rationale. Plan lists it as no change |
| `user-guide/results-assessment.md` | no DR-TMLE mention |
| `src/cleverly/validation/variable_importance.py` | no DR-TMLE mention |
| `src/cleverly/sensitivity/evalue.py` | no DR-TMLE mention |
| `src/cleverly/inference/bootstrap.py` | no DR-TMLE mention |

The theorem page's routes table states that these results inherit the fit's interval and its
limit.

## Evidence

Fast tests, both new:

- `tests/unit/test_conditioning_remainder_drtmle.py` (33 tests). A four-cell law ties `g_0`, the
  estimate `ĝ_t = g_0 + t(h + 2(g_0 − 1/2))` splits each tie, and the limit reduction is handed in.
  `D*` and the subtraction of `D_A` both run through `counterfactual_means(corrections=)` with
  `reduced_corrections(guard=("Q",))`. The leftover equals the independent closed form
  `R_3 + R_4` at `rtol 1e-12`; `|leftover/t| ≥ 0.15` (arm 1) and `≥ 0.10` (arm 0), measured
  0.1878/0.1906 and 0.1353/0.1340; linearity gap `≤ 0.5 t`; `R_3/t` = 0.1875, −0.135417,
  0.322917. Controls: H1, H2 and the finite-support exact reduction give zero. A mirror law gives
  `leftover/s = 0.208333` and zero under mirror H1.
- `tests/unit/test_drtmle_h1_symmetry.py` (12 tests). By quadrature: the Section 5.1 law has GLM
  limits with no covariate coefficients and `L_2(F)`, `L_2(h)` below `1e-10`; law L has
  `L_2(F)` 0.2655/0.2658 and `L_2(h)` 0.2500 (floors 0.2 and 0.05); the constant `ḡ = E[g_0]`
  gives `L_2(h)` 0.3050.

Source mutations of `reduced_correction_parts` (the function `reduced_corrections` delegates to),
each under a hash-verified backup (sha256 `c62f6bb4...`), one process, restored and verified:

| mutation | result |
| --- | --- |
| (a) `d_g = −(qr/g (1_a − g))` | 13 failed: identity (i) and linearity (iv) at every estimand and step, and the first-order guard test |
| (b) `d_g = qr (1_a − g)` (denominator 1) | 13 failed, the same assertions |

Non-registered probes, committed under `reviews/rm40/` with headers that record the command, the
seed rule and the edits from the copy that ran (`cleverly` at `572501b8`):
`drdr_sim.py`, `drdr_analyze.py`, `drdr_summary.log` (the investigation), `lra_mar_sim.py`,
`lra_analyze.py`, `lra_summary.log` (the audit), and `pool_se_ratio.py`. The docs cite only numbers
in the two summary logs: the in-sample ATE SE-ratio range 1.136 to 1.149, the slow-`g` and mirror
bias ladders, and the `lra` `ey[1]` ladder.

No study was run or regenerated. No change is result-determining. `tests/studies/drtmle_properties.py`
changed a comment only; Python module hashes are not gated, so no provenance row is needed.

## Deviations from the plan

| plan | shipped | why |
| --- | --- | --- |
| references: a "limitation" unless a published sentence claims one-wrong validity | a "source defect", quoting Sections 3.2 and 6 | the plan's own rule, once those sentences were read |
| roadmap inserts only RM40b's parts | all parts, with a status column marking RM40a's parts delivered | the task asked for the acceptance split with RM40a's parts marked done |
| pooled SE ratio `1.144 ± 0.0153`, lower bound 1.124 | `pool_se_ratio.py` gives `1.1441 ± 0.0148`, one-sided lower 90% bound 1.1251 | it reads the 3-decimal committed log; the plan's 0.0153 came from the raw CSVs, which are not committed. **RM40b's design test should declare the committed script's output** |
| theorem cites the 1.185 projection | not cited | the number is in `_drdr_predict.log`, which is not committed (plan 3.9: cite only the summary logs). The page cites the in-sample projected SE ratios 0.977 to 0.983 from the log instead |
| a fixed-prediction reduced learner hands in the limit reduction | the test builds the `ReducedSet` with the limit values directly | the library path under test is `reduced_corrections`; a learner keyed on four distinct values would only relabel them |
| the X36 sentence on a projected variance | not added | X36 is not in the roadmap yet (plan 3.8: add it when X21 adds X36) |
| level-4 headings for the projection, bivariate and release subsections | level 3 | `myst_heading_anchors = 3`, and the projection subsection is a link target |

## Checks

ruff format and check over the tree, mypy (110 files), `python -m tests.prose` (no new finding
after splitting eight paragraphs; `--update` leaves the ledger unchanged), `nox -s docs` with `-W`
(build succeeded), LF on every changed file. Targeted tests at `-n 2`: the two new modules, the
DR-TMLE fit, missing, remainder, theorem, influence, Gateaux and oracle-reduction modules, the
known-mechanism, estimated-weight, refusal and link tests (2,607 passed), and the documentation,
red-cell ledger, provenance and method-evidence modules. The full fast suite was not run on this
machine (RM39a1 is using it); CI runs it.

🤖 Generated with [Claude Code](https://claude.com/claude-code)
