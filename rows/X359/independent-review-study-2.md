# X359 review of the repairs of the study edits

This review ran without the installed library. The scripts and `commands.txt` that it names were not kept.

# Verdict — Hold the reading of the declared study pending repair of the whole-study probability.

**1 blocker · 2 major · 1 minor**

The registered design is unchanged. I found no reason to discard the running simulations. The calculation supporting the declaration remains incomplete.

## 1. Whole-study probability — Blocker

I reproduced **0.9553212482** from the 71,800 committed probe rows. Independent 100-node normal quadrature and a separate growth calculation reproduced the five largest misses.

| Gate | Probability of missing |
|---|---:|
| Three-term V | 0.030110038 |
| Known intercept | 0.006475599 |
| Three-term W | 0.004100120 |
| W1 growth | 0.002309667 |
| Three-term intercept | 0.001144592 |

`test_projection_methods_design.py:1184–1284`, `repeated_sizing.py:345–386,798–825`.

The arithmetic works. The sum is incomplete.

| Required check | Finding |
|---|---|
| Primary | Bias and coverage included. The prediction uses the SE-ratio **point**, while the verdict requires the entire 99% interval inside the sanity band. `projection_methods.py:933–937`, `performance.py:195–198,233–235` |
| Calibration | All five arms included. Coverage is inferred from the ratio under a normal approximation, ignoring measured coverage, bias and measured ratio uncertainty. The two within-arm pass probabilities are multiplied. `repeated_sizing.py:357–386,803–825` |
| Rungs | All six signed bias checks included, including the new 16k probe. All six SE-ratio checks against 0.1–10 omitted. `property_verdicts.py:167,2846–2856`, `test_projection_methods_design.py:1270–1274` |
| Controls | Inflated W measured on 10,000 draws. Shrunken uses the measured ratio without averaging over its uncertainty. Wrong-Q is treated as deterministic. `projection_methods.py:670–684`, `test_projection_methods_design.py:1247–1255` |
| C-TMLE | Conditional on successful replay, no finding. The comparison checks unchanged rows and verdicts. I could not independently verify the claimed full replay. `first_run.py:108–112,181–236`, `ctmle_all.py:4–8` |
| GLM | Both ratio, bias and coverage clauses included. No finding on their inclusion. `test_projection_methods_design.py:1256–1269` |
| Growth | Both endpoint comparisons included. No finding on the first-order calculation. `test_projection_methods_design.py:1237–1245,1275` |
| Loss limits | Both 1% limits omitted. `projection_methods.py:747`, `projection_methods_properties.py:63–64`, `property_failures.py:403–418` |

The distinction matters for sparse evidence. With zero losses in 1,000 draws, the one-sided 99% upper confidence limit on the loss rate is 0.004595. At that rate, the chance of exceeding ten losses in another 1,000 draws is **0.007569**. Zero observed losses does not establish zero risk.

The calibration coverage approximation also needs explicit qualification. For V, normal-quantile coverage from the rows is 0.9430, committed plug-in coverage is 0.9522, and the sizing calculation derives coverage entirely from the ratio. `projection_methods_rerun.py:89–115`, `dr_known_three_4k/summary.csv:3`.

The evidence does not establish that the complete probability is below 0.90. It also does not establish the claimed complete lower bound of 0.955.

## 2. Withheld intervals — Major

**Page:** still missing the calibration disclosure and issued-interval results. The existing page discusses withheld GLM intervals. `projection-methods.md:72–74,145–153`.

**Code:** no finding. `--issued` writes the withheld count, reasons, plug-in coverage, issued-only coverage and fraction issued and covered to CSV. `projection_methods_rerun.py:121–150,165–168`.

The committed pilot contains four withheld V intervals and three withheld W intervals. Sparse-arm experimental intervals are issued and must remain in the issued denominator. `_inference_status.py:1668–1678,1970–1974`.

**Gate change:** no finding. The gate continues to use plug-in inference. `schema.py:54–69`.

## 3. Pilot integrity — Major

I changed copies and exercised the extracted test assertions, including re-encoded Parquet copies for the four requested mutations.

| Mutation | Result |
|---|---|
| Unchanged baseline | Accepted |
| Foreign revision metadata | **Accepted** |
| Changed stream | Rejected |
| Deleted one row | Rejected |
| Swapped two later estimates | **Accepted** |
| Changed first estimate | Rejected |
| Negative replicate ID replacing a valid ID | **Accepted** |
| Changed inference status | **Accepted** |
| Wrong summary replicate count | Rejected |
| Changed summary ratio | Rejected |
| Zeroed summary covered count | **Accepted** |
| Header-only correlations | **Accepted** |
| Retained only 200 of 10,000 inflated-control SEs | **Accepted** |

`test_projection_methods_design.py:1102–1108,1151–1181,1193–1196`, `projection_methods_rerun.py:39–59`, `projection_methods_pilot.py:244–260`.

The replacement improves count checking and first-draw verification. It still lacks revision authentication, content digests, exact replicate-key validation and complete control-data validation. The summary coverage tolerance also permits inconsistent counts.

## 4. Registered design — No finding

Verified that `f7d3f720` is the direct parent of `8b4df75f`. The diff contains exactly four files. The summary CSV was replaced by Parquet, a probe/reporting module was added, and the design test changed.

No registered size, seed, stream, margin, law or gate moved. Full-range seed reconstruction found no duplicated sample seeds. Three numeric collisions involved fold seeds, with cross-fitting disabled. `projection_methods.py:90–91,234–315,536,725–747`.

## 5. Other findings — Minor

The cited calculation is stale. `design-review.md:21,33` points to `joint.txt:10–19`, which reports **0.9554869472** using the earlier family calculation. The repaired test gives **0.9553212482**.

The revised V diagnosis appropriately qualifies the finite-sample explanation. No finding. `design-review.md:27`.

## Verification limits

PyArrow, pytest and a library dependency were unavailable. I installed nothing. I decoded the Parquet data directly, ran the extracted probability functions and test assertions, and used the original draw-zero rows as the mutation comparison reference. I could not run native pytest, refit the probes, reproduce the C-TMLE replay, or execute the post-run issuance report. Both repository working trees remained clean.

## Commands and tools

One persistent Bash session. The complete 293-line command transcript, including the Python source used for decoding, recalculation and mutations, is retained in `commands.txt` beside the two checkouts.

- **Shell execution:** `exec_command`, `write_stdin`, `bash`, `stty`, `export`, `unset`, `history`, `echo`, `pwd`, `cd`, `mkdir`, `ls`, `which`, `find`, `dirname`, `ldconfig`.
- **Git:** `git clone --filter=blob:none --no-checkout`, `git sparse-checkout set --no-cone`, `git checkout`, `git fetch origin claude/x359-independent-study`, `git log --first-parent`, `git diff`, `git show`, `git ls-files`, `git rev-parse`, `git status --short`.
- **Inspection:** `cat`, `grep`, `sed`, `nl`, `head`, `tail`, `cut`, `od`, `wc`.
- **Python:** `python -c`, `python -m pip list`, inline Python, `read.py`, `calc.py`, `mut.py`, `quad.py`, `thin.py`, `risk.py`, `seed.py`, `copies.py`, `files.py`. Used the standard library, NumPy, pandas, SciPy and the existing system Zstandard library.
