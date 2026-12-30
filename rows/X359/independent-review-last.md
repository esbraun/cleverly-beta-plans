# X359 independent review of the last two commits

This review ran without the installed library. The transcript `review-commands.txt` that it names was not kept.

# Do not merge these two commits as written

**0 blockers · 3 major · 4 minor**

The reported gate results are reproducible. The remaining problems concern the diagnostic explanations, the scope of the evidence and incorrect documentation.

## 1. `f723e57d` — correction diagnostics

**Major 1 — Incorrect explanation of the subtraction.**  
`src/cleverly/_summary/vocabulary.py:1595–1598,1649–1652`

The printed explanation says the estimate subtracts the treatment corrections **and** their totals. That double-counts the correction conceptually. It also obscures the opposite sign of the reference arm.

The actual calculation is

\[
\hat\beta=\hat\beta_T-M^{-1}P_nw(C_{\rm treated}-C_{\rm reference}).
\]

The outer subtraction is correct. The displayed totals are signed means before applying the inverse Jacobian. They are generally not the amounts subtracted from individual coefficients. The curve likewise subtracts the signed row contribution before solving.

See `src/cleverly/inference/influence.py:7376–7380,7412–7422` and `src/cleverly/validation/drtmle.py:931–963`.

**Minor 1 — Incomplete distance explanation.**  
`src/cleverly/_summary/vocabulary.py:1599–1602`

The distance is the maximum absolute displacement over positive-weight prediction rows for an arm. The explanation describes an individual prediction without identifying the maximum. See `src/cleverly/estimators/reduced.py:831–852`.

| Check | Result |
|---|---|
| TypeError from numeric arm labels | **No finding.** Conversion to `str` is correct at `validation/drtmle.py:923`. |
| Plain-language row names | **No finding.** `vocabulary.py:1545–1546` |
| Failed identity still prints `failed` | **No finding.** Confirmed with a deliberately corrupted stored total. `_score_summary.py:592–617,707–708` |
| Other callers | **No finding.** Ordinary and missing-outcome finite-margin wording is preserved. Partial guards retain their separate explanation. `_score_summary.py:346–374,661–687` |

## 2. `49903b18` — continuous support row

**Major 2 — The interval procedure measured and the interval procedure licensed differ.**

`src/cleverly/_support_families/_projection.py:420–430` inherits the ordinary `_WALD` kinds from `_build.py:30,133`. A Student-t interval receives its own `wald_t` kind under `_support.py:4582,4687–4696`.

The calibration study uses each fit's plug-in interval, including wider Student-t intervals. Reconstructing ordinary normal-Wald intervals from the committed estimates and standard errors produces different coverage.

| Coefficient | Recorded hits / 5,600 | Recorded coverage | Normal-Wald coverage | Bias | Bias / SD |
|---|---:|---:|---:|---:|---:|
| Intercept | 5,311 | 0.948393 | 0.945714 | −0.001952 | −0.03351 |
| V | 5,317 | 0.949464 | 0.940357 | −0.009718 | −0.09954 |
| W | 5,324 | 0.950714 | 0.946071 | +0.010412 | +0.11893 |

All three normal-Wald coverage intervals also clear the calibration band. The documentation should distinguish these calculations and state precisely which procedure the registered gates evaluated.

Sources include `tests/studies/evidence/properties.py:553–566`, `tests/studies/projection_methods_rerun.py:92–96`, and `projection-methods.md:48,92–95,137–153`.

### Registration and reachability

| Dimension | Review |
|---|---|
| Continuous outcome | **No finding.** Gaussian, unbounded. |
| Declared probabilities | **No finding.** The known-mechanism qualifier is required. |
| Guards | **No finding.** Both declared guard configurations reduce to `("Q",)`. `estimators/drtmle.py:856–860` |
| Three terms | Other term counts can reach the row. |
| 4,000 observations | Other sample sizes can reach the row. |
| In-sample, binary treatment, complete, independent, unweighted observations | **No finding.** |
| Interval type | Major 2 above. |

The basis, law and sample-size extrapolation is explicitly disclosed in `_projection.py:355–357,374–380` and `projection-methods.md:427`. It is a real extension beyond the measured setting. I found no concealed restriction to three terms or 4,000 observations.

The support-case implementation correctly selects the group's own draw and fit at `tests/studies/support_cases.py:3044–3058`.

### Recomputed gates

I independently reconstructed the replicate statistics and the 10,000-resample bootstrap intervals.

| Cell | 99% coverage interval | 99% SE-ratio interval | Verdict |
|---|---|---|---|
| Intercept | 0.9403–0.9557 | 0.9632–1.0099 | Pass |
| V | 0.9414–0.9567 | 0.9384–0.9849 | Pass |
| W | 0.9428–0.9579 | 0.9579–1.0046 | Pass |
| Inflated-SE control | 0.9731–0.9832 | 1.2062–1.2669 | Pass |

**No finding.** All three positives satisfy both registered bands. The control's entire SE-ratio interval exceeds 1.07. There was no registered bias gate for this group.

`tests/canonical/projection_methods/properties.csv:13–16` agrees with `projection-methods.md:92–95,137–141,338–351` and `rows/X359/plan.md:285–295,316–318`.

### Withheld intervals

| Term | Withheld | Coverage among issued intervals | Issued and covered / all draws |
|---|---:|---:|---:|
| Intercept | 0 | 0.948393 | 0.948393 |
| V | 3 | 0.949437 | 0.948929 |
| W | 1 | 0.950705 | 0.950536 |

**No finding.** The four withheld intervals all counted as covered plug-in intervals. The page correctly distinguishes the two denominators and reports four withheld out of 28,000 across both calibration groups.

`tests/studies/projection_methods_issued.csv:2–6`, `projection-methods.md:143–156,430`.

## 3. Other groups and evidence claims

**No finding on the numerical gate verdicts.** All 25 gated property cells and the primary test pass. Six further rows have no verdict.

| Group | Recomputed principal readings | Verdict |
|---|---|---|
| Primary | Coverage 0.93875, SE ratio 0.97063, standardized bias −0.02449 | Pass |
| `dr_known_4k` | Coverage 0.95143 / 0.94464, SE ratios 0.99495 / 0.99345 | Pass |
| `dr_both_4k` | Standardized biases −0.00626 / 0.03058 | Pass |
| `ctmle_points_4k` | Standardized biases −0.01231 / −0.01081 | Pass |
| `dr_glm_4k` | Coverage 0.97710 / 0.94722, SE ratios 1.16062 / 0.99763 | Pass |
| `dr_slow_4k` | Standardized biases −0.75957 / −0.57008 | Pass |
| `dr_slow_16k` | Standardized biases −1.19959 / −0.67766 | Pass |
| `dr_slow_64k` | Standardized biases −1.54388 / −0.91063 | Pass |
| Slow growth | Lower 99% endpoints 0.6340 / 0.2136 | Pass |
| Shrunken-SE control | Upper SE-ratio endpoint 0.7143 | Pass |
| Wrong-outcome controls | Standardized biases +5.3237 / −67.9677 | Pass |

The secondary spread readings and second-run comparison values also agree.

Sources are `performance-tests.csv:2`, `properties.csv:2–32`, and `projection-methods.md:63,81–111,121–195,216–226`.

**Major 3 — Conclusions exceed the gates.**

- `projection-methods.md:179–180` claims the theoretical rate and that no interval guards against the error. The gates establish signed bias beyond the margin and positive endpoint growth. They establish neither assertion.
- `projection-methods.md:195–196,228–229` attributes all improvement to targeting and says the slope bias is removed. The comparisons establish improvement and equivalence within a margin.
- `conditional-effects.md:1001–1003` calls the point unbiased. Passing a ±0.25 SD equivalence gate does not establish zero bias.

**Minor 2 — Incorrect slow-ladder conclusion.**  
`projection-methods.md:425` says both coefficients exceed one SD of bias at 64,000 observations. The slope is **−0.9106 SD**. The page itself gives the correct number at lines 177 and 377.

## 4. Other findings

**Minor 3 — Stale gate count.**  
`docs/technical-reference/index.md:50` still says 21 gated cells. There are 25. The count of 26 in `method-evidence/red-cells.md:1280` correctly includes the primary test.

**Minor 4 — Stale descriptions of the measured configurations.**

- `tests/studies/support_cases.py:3035–3040` says every case uses law P. The new case uses law two.
- `projection-methods.md:22–23` describes the common target as the projection on `(1, W1)`, omitting the new target.
- `conditional-effects.md:1138–1140` places the estimated-mechanism row after the continuous row and calls it “the same fit.” Its registry entry remains binary and point-only.

**No finding** on the few-cluster follow-up. All 42 committed X359 readings pass their standing, bias, width and control checks. See `tests/diagnostics/x359_projection/reading.csv:2–43` and `few-cluster-point-estimands.md:195–206`.

## Verification limits

- The installed environment lacked `narwhals` and `pyarrow`. I installed nothing. I tested the correction verdict and detail-rendering functions in isolation and decoded both committed Parquet files directly.
- I did not rerun the estimator simulations, the issuance refits, the pilot or the complete unit suite. The issuance counts were checked against the committed separate CSV.
- I verified the recorded run commit at `run.log:3` and its unchanged-group check at `run.log:13`.
- Both repository working trees remained clean.

## Commands and tools

The complete 182-line command transcript, including the inline Python calculations, failed import attempts and bootstrap reconstruction, is saved as `review-commands.txt` in the requested review directory.

The complete command inventory was `bash`, `mkdir`, `cd`, `git clone`, `git sparse-checkout set`, `git checkout`, `git show`, `git diff`, `git log`, `git rev-parse`, `git status`, `export`, `set`, `read`, `grep`, `sed`, `head`, `tail`, `cut`, `nl`, `ls`, `cat`, `ldconfig`, `wc` and `python`.

Tools used were the cloud runtime guidance reader and a single persistent shell session. Python used its standard library, NumPy, SciPy and the installed Zstandard library. No installation, push or repository modification was performed.
