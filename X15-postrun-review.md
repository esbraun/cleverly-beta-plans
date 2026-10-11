# X15 post-run review (PR #276)

Reviewer: post-run reviewer, 2026-10-08. Branch `agent/beta-x15` at `75ff488a` (= PR head,
`MERGEABLE`), worktree `cleverly-tmle-beta-x15`, its own `.venv` (`cleverly.__file__` asserted
under the worktree). Diff read against `origin/main` = `934fe866` (= merge base). No file in the
repository was edited, committed or pushed. Probe scripts and logs written here only:
`_x15pr_repro.py`, `_x15pr_vardir.py`, `_x15pr_tests.log`, `_x15pr_tests2.log`, `_x15pr_prose.log`.

## Verdict

**Approve after one doc-only fix (H1) and one scoping sentence (M1).** Neither moves a study,
so nothing is regenerated. The three runs are clean: each ran at a pushed commit carrying its
own declaration, the committed rows reproduce bit for bit at HEAD, the cached Python phase is the
right declaration's, and the lower `--reference-jobs` re-run is result-neutral. The known-mechanism
inference itself (complete-data TMLE, DR-TMLE at every guard, LTMLE with every factor declared) is
correct, and the variance-direction result matches the projection theory to four digits. The
defect is in the claims: several sites say "consistent for any outcome regression, exact curve,
interval not conservative" without the complete-data condition, and so cover missing outcomes and
the controlled direct effect, where a second mechanism is estimated.

| id | severity | one line |
| --- | --- | --- |
| H1 | High | "any outcome regression / exact curve / not conservative" claimed for missing outcomes and the CDE, where π̂ or q̂_z is estimated |
| M1 | Medium | the DR-TMLE known-mechanism page and contract do not say that a declared `g_A` leaves the `delta=` route outside the established case; X15 also newly admits `n_bootstrap=` there |
| L1 | Low | the variance-direction renderer prints one ratio on both rows and drops the declared SE-ratio half of the report |
| L2 | Low | LTMLE "usual double-robust conditions apply to the censoring factor alone" reads as a one-wrong interval claim |
| L3 | Low | global `ARMS` prefixes `ey0`/`ey1`/`ey2`/`att`/`atc` carry X15-specific text ("three arms") |
| L4 | Low | the implementation matrix row omits Moore and van der Laan (2009), the point-TMLE source |
| L5 | Low | the calibration cell's R = 2,000 has no pass-probability computation in the design test (brief rule of 2026-10-07) |
| L6 | Low | the `--cache` reuse checks only the replicate count, not the commit or seed |
| I1 | Info | manifests record `cleverly_worktree_clean: false` (non-declared run form); clean state verified here by reproduction instead |
| I2 | Info | `point-treatment-tmle.md:28` still routes "one nuisance inconsistent" to DR-TMLE; pre-existing, RM40a scope |

## 1. Science

### 1a. Is the known-mechanism inference correct?

Yes, for every case that the registered studies measure.

| path | reading | evidence checked |
| --- | --- | --- |
| point TMLE, complete data, arm means, ATE, RR, OR, ATT, ATC, multi-arm, CV-TMLE, incremental, discrete MTP | with `g = g_0` the remainder `P_0[(g−g_0)/g (Q̄−Q̄_0)]` is 0; the curve is `D*(Q̄_∞, g_0)`. ATT/ATC algebra at `point-treatment-tmle.md:633-644` is right; incremental drops the `(A−g)` term (Kennedy remark) | study `known-treatment-mechanism`: 24/24, 12/12, 21/21; calibration cell SE ratio 0.986–1.066, coverage 0.941–0.966; R `tmle` pairs agree to 1e-8 |
| DR-TMLE, complete data, guards `()`, `g`, `Q`, `Qg` | Theorem 1 at `g_n ≡ g_0`. Under `"Q"`, `g*` moves along `Q_r/g_0`, a function of `g_0`, so H2 (and `R_3 ≡ 0`) is kept | study `known-treatment-mechanism-drtmle`: 34/34, 17/17, 4/4; property SE ratios 0.972–0.979 |
| LTMLE, every treatment and censoring factor declared | sum of node products, each 0 | study `known-node-mechanisms`: 12/12, 6/6, 2/2 |
| simulated-confounding flip | `g_s = (1−s) g_0 + s g_0(1−a)` is right for a binary flip independent of `(W, A)` (`simulated_confounding.py`, `flipped_mechanism`) | read |

### 1b. Does every claimed interval fall in an established case?

No. See **H1** and **M1**. The complete-data claims are established. The claims that are written
without the complete-data condition reach two compositions where a second mechanism is estimated:

| composition (supported, no refusal) | estimated mechanism | remainder with `g_A = g_0` | established? |
| --- | --- | --- | --- |
| `TMLE` with `delta=` (route `missing_outcome`) | `π̂ = P(Δ=1 \| A, W)` | `P_0[(1 − π_0/π̂)(m̂ − m_0)]`, a product; non-zero when `Q̄` is wrong | only under the ordinary both-consistent TMLE conditions |
| `TMLE` with `intermediate=` (CDE) | `q̂_z(a, W) = P(Z=z \| A=a, W)` (`direct_effect.py:53`) | product of `q̂_z` error and outcome error | same |
| `DRTMLE` with `delta=` on declared data (route `randomized_missing_outcome`, `composite.py:122-126`) | `π̂` (`ĝ_Δ`) | Díaz and van der Laan (2017) eq. (21) term, linear in `ĝ_A ĝ_Δ − g_0` | **no** in the one-wrong case. `LINEAR-REMAINDER-AUDIT.md` simulation 1 used exactly a known `g_A`: `ey[1]` bias −0.24/−0.60/−0.98 SD, coverage 0.893/0.920/0.850 at n = 1k/4k/16k |

X15 did not create the DR-TMLE `delta=` route; it moved the known array onto the data. It did
widen it: the `treatment_probabilities=` + `n_bootstrap=` refusal is gone
(`tests/unit/test_drtmle_missing.py:641-669` now admits it at both guards), and the full-refit
bootstrap range inherits the estimator's bias.

### 1c. The variance direction (0.989, 99% CI 0.980–0.998)

Correctly interpreted, and now checked against theory. A maximum-likelihood mechanism in the
saturated `W_2` model has curve `D − Π(D | S)` with `S = (A − g_0)(1, W_2)` (Moore and van der
Laan 2009, Section 4.2; Petersen et al. 2014, Section 3.7). `_x15pr_vardir.py` fits the
known-mechanism TMLE at n = 1,000,000 with the wrong outcome regression and projects its ATE
curve:

| quantity | predicted | measured (committed `properties.csv`) |
| --- | --- | --- |
| estimated-over-declared SD ratio | **0.9886** | 0.9888 (0.9803 to 0.9975) |
| parametric fit's reported IC SD over its true SD | 1.0104 | 1.0372 / 1.0249 = 1.012 (SE ratios of the two rows) |

So the ratio below one is the projection gain, of the predicted size, and the parametric fit's
reported SE is conservative by the predicted ~1%. The page's reading ("a smaller spread for the
estimated mechanism") is right. The size is small because `Q̄` omits only `W_2`-related terms;
the Moore and van der Laan Table IV gain (≈1.45) is law-dependent and is not a prediction for this
law. Recommend (optional) printing the 0.9886 prediction beside the row, and see L1.

## 2. Run integrity

| check | result |
| --- | --- |
| run HEAD = pushed commit | `25dfe2e3` (run 1), `de9f5626` (runs 2, 2b, 2c), `f3566c9c` (run 3): each is on `origin/agent/beta-x15` (`git branch -r --contains`) |
| the commit carries the declaration | for every manifest, every `study_module_sha256` and `reference_sha256` entry equals `sha256(git show <commit>:<path>)` (`/tmp/x15hash.py` output: all `at_commit=OK`) |
| post-run edits | `src/` is byte-identical from `25dfe2e3` to HEAD. Study modules that differ at HEAD: `known_mechanism_properties.py` (the `declared_cells` → `declared_truths` rename) and the `document=` path of the DR-TMLE and LTMLE `StudyRecord`s. All result-neutral |
| bit-for-bit reproduction at HEAD | `_x15pr_repro.py` recomputed replicates 0, 1, 537, 999 of every scenario: 48 TMLE rows max abs diff 0; 68 DR-TMLE rows 9.7e-17; 24 LTMLE rows 0 (estimate, SE, initial estimate) |
| reduced `--reference-jobs` is neutral | Python: each replicate draws from `draw_replicate(STUDY, …)` and fits deterministic GLMs, and the Python phase ran at `--jobs 12` in every run. R: `drtmle` 1.1.2 at `538a3a2`, `make_validRows` returns `list(seq_len(n))` at `cvFolds = 1` with no `sample()` (`R/utils.R:369-382`), and `se_cv = "none"` makes `se_cvFolds = 1`. `Qn`, `gn` are supplied and the reductions are `glm`. Rows are re-sorted by key after collection. No RNG reaches a result |
| cached Python phase | `_x15_run2b_cache` was a fresh directory filled by run 2b at `de9f5626` (python rows 23:25), and run 2c ran at the same commit ("reusing the cached Python phase"). Its 17,000 python rows equal the committed `cleverly-known-mechanism-drtmle` rows (max diff 1e-16). Its `reference-results.csv` (00:50, run 2c, "fitting 5000 samples on 3 cores") equals the committed R rows. The property phase is never cached, so run 2c computed it at `de9f5626` |
| run 1 manifest hashes the old properties module | correct as recorded: `0f64b90f…` is the `25dfe2e3` blob. Python hashes are ungated (CLAUDE.md, brief); `tests/unit/test_study_provenance.py` passes (module list complete by name). No provenance-revisions row is needed |

## 3. Evidence integrity

| check | result |
| --- | --- |
| artifact hashes | every `sha256` entry of the three manifests matches the worktree file and the HEAD blob |
| LF | 92 changed files: 86 `i/lf w/lf`, 6 `i/-text` (gzip) |
| declared cells vs published | for each study `{(family, cell)}` of `STUDY.property_cells` equals the `properties.csv` set; every `declared_truths()` truth equals the property-replicate truths; replicates per cell 1,000 / 500 / 2,000 as declared |
| grid, index, red-cell table | 64 registered studies, 64 pages, 63 grid rows (the learned-rule boundary page has no row, as the index states). Grid headline numbers match `summary.csv`: worst |bias| 0.0955 / 0.0562 / 0.0242, lowest coverage 0.9330 / 0.9400 / 0.9350. Red-cell row counts 57 = 24+12+21, 55 = 34+17+4, 20 = 12+6+2 |
| implementation matrix | row present at `docs/technical-reference/index.md:22`; see L4 |
| three-page split | each page has one level-one heading; the two moved `StudyRecord.document` paths and anchors resolve; the generated blocks are in sync (tests below) |
| new renderers (`document.py:383-400`) | `known_mechanism_accuracy` and `bootstrap_coverage` are right. `variance_direction`: see L1 |
| harness classification | `known_mechanism_accuracy` and `bootstrap_coverage` endpoint-gated with per-row checks that mirror the verdicts; `variance_direction` diagnostic. Adds checks; weakens nothing |
| targeted tests, `-n 2` | design, provenance, red-cell ledger, runner parity, doc links, doc prose, and `test_method_evidence.py -k "known or provenance or ledger or parity or link or prose or grid or index or count"`: **3,171 passed, 75 skipped**. X15 units, `test_drtmle_missing.py`, `test_refusals_before_the_nuisance_fit.py`: **255 passed** |

## 4. Docs

- STE prose: `python -m tests.prose` reports no gated finding in an X15 file; the one advisory
  long sentence in the new section (`point-treatment-tmle.md:651`) is a quotation. The ledger tests
  pass. Docs CI (`-W`) passes.
- numpydoc: the new docstrings (`_companion_declares_mechanism`, `flipped_mechanism`,
  `known_mechanism_carried`) are in form; docs CI passes.
- DR-TMLE interval wording: `theorem.md:96-125` and `known-mechanism-dr-tmle.md:3-10, 158` scope
  the DR interval to the declared complete-data case. Good, with the gap in M1.
- The DRTMLE routing in the known-mechanism table is gone
  (`point-treatment-tmle.md:628`: "Use the declared mechanism"). Line 28 is I2.

## 5. Roadmap

The X15 row and section are gone, no `#x15-` link remains, and X35 sits at 2.2 with its section
and acceptance list (`docs/roadmap.md:148, 551-576`). Its dependency names "the shipped known
treatment mechanism".

## 6. CI

All nine checks pass (details at the end).

## Findings

### H1 (High). Unconditional "any outcome regression" claims reach missing outcomes and the CDE

**Where.**

| file:line | text |
| --- | --- |
| `docs/technical-reference/point-treatment-tmle.md:606-610` | "With g=g_0 the remainder … is zero. The estimate is then consistent for any limit Q̄_∞ … Its influence curve is exactly D*(Q̄_∞, g_0)" |
| `docs/technical-reference/point-treatment-tmle.md:614` | the row "arm means, ATE, RR, OR, PAR, PAF, regimes, MSMs, **a controlled direct effect, missing outcomes** \| the ordinary curve at g_0, which is the exact influence curve" |
| `docs/technical-reference/point-treatment-tmle.md:626` | "the declared design mechanism \| an interval that is not conservative, for any outcome learner" |
| `docs/user-guide/data-design.md:84-85` | "Every method divides by the declared probabilities … The estimate is then consistent for any outcome learner, and the interval is not conservative." (a `CausalStudy` with `missingness=` reaches both missing-outcome routes) |
| `docs/technical-reference/inference.md:24-26` | "its exact influence curve for any outcome regression. The interval is therefore not conservative." |
| `src/cleverly/estimators/tmle.py:1125-1126` | `treatment_probabilities` docstring: "consistent for any outcome learner and its interval is not conservative" |
| `src/cleverly/data/known_mechanism.py:4-7` | module docstring, same claim |

**Evidence.** With `delta=` the fit divides by `g_0 π̂`; the remainder is
`P_0[(1 − π_0/π̂)(m̂ − m_0)]`, which is not zero when the outcome regression is wrong. With
`intermediate=` it divides by `g_0 q̂_z` (`direct_effect.py:53`). On `DRTMLE` with `delta=` the
declared data select `randomized_missing_outcome` (`composite.py:122-126`), whose one-wrong term is
linear in `π̂ − π_0`; `LINEAR-REMAINDER-AUDIT.md` simulation 1 used a known `g_A` and measured
`ey[1]` coverage 0.850 at n = 16k. None of these compositions is refused. The `inference.md` text
is also wrong for `DRTMLE` under the `"Q"` guard, whose curve is `D* − D_A − D_Y` at the fluctuated
`g*` (`theorem.md:106-111`).

**Remediation (doc-only, no study moves).** Scope each claim to the case where every mechanism the
fit divides by is declared, which for point treatment means complete data with no `intermediate=`.
Move "a controlled direct effect, missing outcomes" out of row 614 into a row of their own:
"the declaration replaces `g_A` only. The missingness (or intermediate) mechanism is estimated, so
the remainder is the product of its error and the outcome error, and the ordinary TMLE conditions
apply." For `DRTMLE` with `delta=`, link the RM40 statement that a known `g_A` alone is not enough.
Apply the same qualifier at `data-design.md:84-85`, `inference.md:24-26`, `tmle.py:1125-1126` and
`known_mechanism.py:4-7`. Re-run `python -m tests.prose` and `--update`.

### M1 (Medium). The DR-TMLE `delta=` route on declared data is not marked as outside the established case

**Where.** `docs/technical-reference/method-evidence/known-mechanism-dr-tmle.md:159` ("the
cross-fitted, nested, bivariate and missing-data paths have exact-law evidence only");
`docs/technical-reference/dr-tmle/theorem.md:96-125` (the new section does not mention `delta=`)
and `:202` (the conditions row now lists "a declared known mechanism" as the randomization
condition); `src/cleverly/estimators/drtmle.py:405-411` ("reads the declaration … at every
`delta=` setting"); `tests/unit/test_drtmle_missing.py:641-669` (the bootstrap refusal is lifted).

**Evidence.** Section 1b. The exact-law tests give the observation mechanism its exact table (H2),
so they cannot see the eq. (21) term. Line 159 reads as an evidence gap, while the gap on the
missing-data path is a theory gap. RM40a item 6 (`RM40-plan.md:315-330`) will correct
`theorem.md:95-192`, but its site list does not name `known-mechanism-dr-tmle.md:159` or the
`drtmle.py:405-411` docstring.

**Remediation.** Add one sentence to the X15 section of `theorem.md` and to the Limitations row:
"With `delta=`, a declaration supplies `g_A` only. The observation mechanism is estimated, so with a
wrong outcome regression the interval of the randomized missing-outcome route is not established
([RM40](../../roadmap.md#rm40-…))." Alternatively add both sites to RM40a's list before X15 merges.
Do not refuse the composition: it is valid under both-consistent nuisances.

### L1 (Low). The variance-direction rows print one ratio twice and drop the SE-ratio half

**Where.** `tests/studies/evidence/document.py:394-400`;
`docs/technical-reference/method-evidence/known-treatment-mechanism.md`, the two
`variance_direction` rows and lines 117-120.

**Evidence.** Both rows show "estimated-over-declared spread ratio 0.9888, 0.9803 to 0.9975",
because the ratio is stored on both rows. `X15-plan.md:405` declared that the row reports "the
empirical-SD ratio … and the estimated-g SE ratio; expected < 1 and > 1 (C3)". `properties.csv`
holds `se_ratio` 1.0249 (declared) and 1.0372 (parametric), but the page shows neither. The PR
body does not list this as a deviation.

**Remediation.** Render each row's own empirical SD and SE ratio, and the ratio once (on the
parametric row). Add one sentence that the parametric SE ratio exceeds the declared one, as C3
predicts. Optionally cite the projection prediction 0.9886 (section 1c).

### L2 (Low). LTMLE "usual double-robust conditions" with estimated censoring

**Where.** `docs/technical-reference/longitudinal-tmle.md:588-589`;
`method-evidence/known-node-mechanisms-ltmle.md:66-71`.

**Evidence.** With the treatment declared, a wrong outcome regression and an estimated censoring
factor, consistency needs the censoring factor consistent. The interval is then conservative for a
correct parametric censoring model and not established for a flexible learner, as for point TMLE
(`point-treatment-tmle.md:626-628`). "The usual double-robust conditions apply" can be read as a
one-wrong interval claim. The registered cell uses a saturated logistic censoring model, the
conservative case (measured SE ratio 0.997).

**Remediation.** Reword: "the censoring factor must be consistent. With a wrong outcome regression
the interval is conservative for a correctly specified parametric censoring model, and it is not
established for a flexible learner."

### L3 (Low). Global arm prefixes carry X15-specific text

**Where.** `tests/studies/evidence/descriptions.py:44-52` (`"ey0": "arm-0 mean, three arms"`,
`"ey1"`, `"ey2"`, `"att"`, `"atc"`, `"ate_regimen": "… two-node SMART"`).

**Evidence.** `_ARM` matches every family's cell names. No other registered study has such a cell
today (checked over all 64 records), but a future `ey1__…` or `att__…` cell gets "three arms"
silently.

**Remediation.** Key these by `(family, arm, base)` in `ARM_CELLS`, or rename the X15 cells with a
distinctive prefix. No regeneration: descriptions are not hashed.

### L4 (Low). The implementation matrix omits the point-TMLE source

**Where.** `docs/technical-reference/index.md:22`.

**Evidence.** The source column names van der Laan and Gruber (2012) and Benkeser et al. (2017).
The point-TMLE contract rests on Moore and van der Laan (2009), Sections 2 and 5
(`point-treatment-tmle.md:608-609`).

**Remediation.** Add "Moore & van der Laan (2009)" to the column.

### L5 (Low). No pass-probability computation for the calibration cell

**Where.** `tests/unit/test_known_mechanism_study_design.py` (no calibration sizing);
`known_mechanism_properties.CALIBRATION_REPLICATES = 2_000`.

**Evidence.** The brief (2026-10-07) requires the design test to show a pass probability of at
least 0.90 under perfect calibration. A normal approximation at R = 2,000 gives about 0.9; the
brief's own anchors (0.80 at 1,600, 0.95 at 2,400) bracket it. The cell passed (SE ratio
0.986–1.066), so nothing is re-run.

**Remediation.** Add the computation to the design test for the record, or note in the PR body
that the declaration predates the rule.

### L6 (Low). The cache reuse is keyed on the replicate count only

**Where.** `tests/canonical/regenerate.py:220-227, 262-270`.

**Evidence.** Any directory holding the three files with the right replicate count is reused, with
no check of commit, seed or study. X15 used it correctly (section 2), but nothing enforces it.

**Remediation.** Out of X15's scope. Write the commit and the study's seed into the cache and
refuse a mismatch; fold into RM39.

### I1 (Info). `cleverly_worktree_clean: false`

All three manifests record `false`, because the runs wrote into the study directory (the
non-declared form, `tests/canonical/declared_run.py:1-10`). 55 other manifests do the same. The
clean state is therefore attested by the progress log, and here by the bit-for-bit reproduction.
Future studies could use the declared-run form.

### I2 (Info). `point-treatment-tmle.md:28`

"you expect one nuisance to be inconsistent and still want an interval → DR-TMLE" remains. It is
pre-existing and listed in `RM40-plan.md:63, 360` for RM40a.

## 6. CI (`gh pr checks 276`)

Run 37752439994 at `75ff488a`: all nine checks pass, so there is no failure to explain. lint 18 s, typecheck 39 s, docs (`-W`) 1 m 23 s, package 35 s, minimal-install pandas 20 s and polars 23 s, tests 3.11 34 m 58 s, tests 3.12 19 m 58 s, tests 3.13 18 m 11 s. The full fast suite therefore passed on Linux on all three Python versions.
