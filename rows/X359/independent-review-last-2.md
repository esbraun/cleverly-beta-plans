# X359 closing check of the repairs

This check ran without the installed library. The transcript `commands.md` that it names was not kept.

## Verdict — Do not merge yet.

**1 blocker · 1 major · 2 minor**

The revised calculation reproduces **0.93153337**. It still omits a way the study can fail. The completed study stands. No new draws are needed for this review.

## First reading — Study repairs

### 1. Whole-study probability — Repaired in part · Blocker

`tests/unit/test_projection_methods_design.py:1197–1340`

I independently recomputed the prediction from all 71,800 committed probe rows.

| Added check | Probability of missing |
|---|---:|
| 4k rung, intercept | 1.39 × 10⁻²²⁷ |
| 4k rung, slope | 6.23 × 10⁻²⁴² |
| 16k rung, intercept | 1.40 × 10⁻¹⁷² |
| 16k rung, slope | 2.66 × 10⁻¹⁹¹ |
| 64k rung, intercept | 1.99 × 10⁻¹⁷⁷ |
| 64k rung, slope | 1.00 × 10⁻¹³⁶ |
| Primary SE ratio, whole 99% interval | 1.13 × 10⁻¹⁹ |
| Primary loss limit | 2.41 × 10⁻²⁵ |
| Known and three-term loss limits, each | 4.22 × 10⁻⁵⁵ |
| Both-correct loss limit | 2.49 × 10⁻⁷ |
| GLM loss limit | 1.73 × 10⁻¹¹⁶ |
| 4k rung loss limit | 0.000005410 |
| 16k and 64k loss limits, each | 0.007568534 |

The primary ratio is 0.982498, with projected interval half-width 0.037314. The repair correctly requires the entire interval inside 0.80–1.20.

The rung calculation conservatively requires the entire interval inside 0.1–10. The registered gates require only the point. The distinction has no material numerical effect here.

`tests/studies/evidence/property_verdicts.py:2846–2856`, `tests/studies/evidence/performance.py:195–198,233–235`

**Remaining omission.** Passing the 1% loss limit is insufficient. Both phases also require verdicts to survive adverse assignments of missing outcomes.

For example, consider two lost fits out of 5,600 and 5,203 covered survivors.

| Reading | Lower 99% coverage endpoint | Verdict |
|---|---:|---|
| 5,203 / 5,598 | 0.920162 | Pass |
| 5,203 / 5,600 | 0.919813 | Fail |

Two losses are within the permitted 56. The actual accounting rejects this example. The prediction's `kept()` calculation accepts its loss count and never evaluates the adverse assignment.

`tests/studies/evidence/failures.py:12–25,437–516`, `tests/studies/evidence/property_failures.py:1061–1109,2693–2721,3215–3224`, `tests/studies/evidence/property_verdicts.py:3170–3175`

The asserted complete lower bound therefore remains unestablished. This does **not** establish that the complete probability falls below 0.90.

**Other clauses**

- Calibration — Repaired in part. Separate coverage and ratio misses now include probe uncertainty. Normal-quantile coverage remains a proxy for the plug-in procedure. Lower coverage is not uniformly conservative for a two-sided band. `projection_methods_rerun.py:103–109,129`, `test_projection_methods_design.py:1244–1266`.
- Controls — Repaired. Shrunken-ratio uncertainty is included. No finding on the inflated control. `test_projection_methods_design.py:1285–1298`.
- GLM, growth and signed rung bias — No finding on inclusion. `test_projection_methods_design.py:1276–1283,1304–1323`.
- C-TMLE — No finding. All 9,600 committed replicate rows and four summary rows matched the first run exactly on the compared fields. `first_run.py:108–125,181–236`, `run.log:11–13`.

### 2. Withheld intervals — Repaired

No finding. The page identifies the plug-in denominator, explains the withheld intervals and gives issued-only coverage.

| Coefficient | Withheld | Issued coverage | Issued and covered / all |
|---|---:|---:|---:|
| Intercept | 0 | 0.948393 | 0.948393 |
| V | 3 | 0.949437 | 0.948929 |
| W | 1 | 0.950705 | 0.950536 |

The pilot separately contains four withheld V intervals and three W intervals. Sparse-arm intervals remain included.

`projection-methods.md:143–162,440`, `projection_methods_issued.csv:2–6`, `projection_methods_rerun.py:148–163`

### 3. Pilot integrity — Repaired

All three committed files matched their recorded SHA-256 digests.

| Mutation | Result |
|---|---|
| Foreign revision metadata | Rejected |
| Changed stream | Rejected |
| Swapped two later estimates | Rejected |
| Negative replicate ID | Rejected |
| Changed inference status | Rejected |
| Zeroed covered count | Rejected |
| Header-only correlations | Rejected |
| Only 200 inflated-control SEs retained | Rejected |

Exact replicate keys, first-draw inference statuses and control counts now have additional checks. Deleted rows, changed estimates and altered summary values also necessarily change the pinned digest.

`projection_methods_rerun.py:49–61`, `test_projection_methods_design.py:1157–1194`

No finding on the requested mutations. The digest establishes byte identity. The committed Parquet metadata contains no independent source-revision record.

### 4. Registered design — No finding

No size, seed, stream, margin, law or registered gate moved in the eight-file repair diff.

`projection_methods.py:90–118,234–315,725–747`, `projection_methods_properties.py:63–64`

### 5. Stale calculation — Open · Minor

The plans review still cites 0.955 and its supporting calculation still gives 0.9554869472. The library page distinguishes the declaration figure from the revised prediction.

`rows/X359/design-review.md:21`, `rows/X359/evidence-build-review/joint.txt:19`, `projection-methods.md:216–221`

No finding on the qualified V diagnosis.

## Second reading — Diagnostics and support

### 1. Correction explanation — Repaired in part · Major

The revised summary correctly identifies treated minus reference and removes the explicit double subtraction. It says the totals are subtracted “on the coefficients’ scale.”

The actual operation is

\[
\hat\beta=\hat\beta_T-M^{-1}P_nw(C_T-C_R).
\]

The displayed totals precede the joint solve. Each coefficient's adjustment can depend on several displayed totals.

More importantly, the individual diagnostic still says “the estimate subtracts the mean of this term.” That wording applies to both arm rows and total rows, including the reference arm. It remains incorrect.

`src/cleverly/_summary/vocabulary.py:1595–1598,1649–1653`, `src/cleverly/validation/score.py:1182–1187`, `src/cleverly/validation/drtmle.py:931–963`, `src/cleverly/inference/influence.py:7376–7380,7412–7422`

**Distance explanation — Repaired.** The maximum over positive-weight prediction rows is now explicit. `vocabulary.py:1599–1602`, `reduced.py:831–852`.

**Other diagnostic checks — No finding.** Numeric labels, plain-language names, failure reporting and separate partial-guard explanations are preserved. `validation/drtmle.py:923`, `vocabulary.py:1540–1546`, `_score_summary.py:346–374,592–617`.

### 2. Continuous support row — Repaired in part · Minor

The page now distinguishes the registered plug-in procedure from ordinary normal-Wald inference. I independently recovered the following results.

| Coefficient | Registered hits | Normal-Wald hits | Normal-Wald 99% coverage interval |
|---|---:|---:|---|
| Intercept | 5,311 | 5,296 | 0.9374–0.9532 |
| V | 5,317 | 5,266 | 0.9317–0.9482 |
| W | 5,324 | 5,298 | 0.9378–0.9536 |

All three normal-Wald intervals clear the calibration band. The support row excludes Student-t inference.

`projection-methods.md:143–147,436`, `_projection.py:374–381,422–433`, `_support.py:4582,4687–4696`

**New imprecision.** The support row says fewer than 40 deciding rows produce a Student-t interval. Below three deciding units, inference is withheld. The threshold also uses a rounded effective count.

`_projection.py:379–380`, `_inference_status.py:291,1668–1687`, `influence.py:1098–1103`, `cluster.py:1832–1846`

**Registration and reachability — No finding.** The law, basis and sample-size extrapolation is disclosed. The support case selects the appropriate group. `_projection.py:355–381`, `support_cases.py:3037–3059`, `projection-methods.md:437`.

### 3. Conclusions exceeding the gates — Repaired

No finding on the previously identified claims.

- The ladder now claims bias beyond the margin and endpoint growth. `projection-methods.md:180–187`.
- The targeting comparison now describes the observed improvement and bias-gate result. `projection-methods.md:199–203,237–238`.
- The both-correct result now claims equivalence within 0.25 SD. `conditional-effects.md:1001–1005`.
- The 64k readings correctly distinguish 1.54 SD from 0.91 SD. `projection-methods.md:434`.

The separate whole-study probability claim remains subject to the blocker above.

### 4. Remaining findings

| Previous finding | Status | Evidence |
|---|---|---|
| Stale gated-cell count | Repaired | `index.md:50`, `properties.csv:2–32` |
| Wrong support-case law | Repaired | `support_cases.py:3037–3042` |
| Missing three-term target | Repaired | `projection-methods.md:22–24` |
| Estimated-mechanism row described as the same continuous fit | Repaired | `conditional-effects.md:1140–1142` |
| Numerical verdicts | No finding | `performance-tests.csv:2`, `properties.csv:2–32` |
| Few-cluster follow-up | No finding, all 42 recorded checks pass | `tests/diagnostics/x359_projection/reading.csv:2–43` |

## Regression check

No estimator, registered study configuration or committed result changed. The new support-row threshold wording is the identified documentation regression. `git diff --check` passed. The library working tree remained clean.

## Verification limits

Neither pytest nor PyArrow was installed. I used a standalone Parquet reader, independent numerical calculations and mutated copies evaluated against the actual recorded digest assertions. I did not execute the complete test suite, refit the first draws or repeat the bootstrap. No study observations were regenerated.

## Commands and tools

The complete shell transcript, including the numerical calculations, Parquet decoder and mutation scripts, is recorded in `commands.md` in the requested review workspace. Repository-owner and workspace strings are represented by variables.

- **Session** — `bash --noprofile --norc -i`, `unset`, `export`, `stty`, `history`.
- **Setup** — `mkdir -p`, `cd`, both supplied `git clone --filter=blob:none --no-checkout` commands, both supplied `git sparse-checkout set --no-cone` commands and both pinned `git checkout` commands.
- **Repository inspection** — `git fetch origin claude/x359-independent-study claude/x359-independent-last`, `git show`, `git diff --stat`, `git diff -U1`, `git diff --name-only`, `git diff --check`, `git grep`, `git status --short`, `git status --porcelain`.
- **File inspection and script preparation** — `cat`, `head`, `tail`, `grep`, `sed`, `nl`, `find`, `ls`, `wc`, `cut`, `sort`, `uniq`, `od`, `strings`, `which`, `ldconfig`, `echo`, `printf`.
- **Calculations and verification** — `python -c`, `python -`, `python read.py`, `python meta.py`, `python calc.py`, `python mut.py`, `python canon.py`, using Python standard-library modules, NumPy, pandas, SciPy and the existing system Zstandard library.

One shell session was used. Nothing was installed or pushed.
