implement

X185 Windows upkeep, rev 1. Plans main `05da93818f1664b3ee6530047883ed818d7340c8`. Code audit/x185 `0702408acf61403683baac7910fdd8388f15d396`.

Blockers 0, majors 0, minors 0, nits 0.

## Verified claims

Paths below are relative to tests/unit or src/cleverly. This is a design review. Observed failures come from the existing Windows log. The proposed green runs, precision comparison, peak measurements, bitwise comparisons and mutation checks remain implementation gates.

| Claim | Verdict |
| --- | --- |
| 1. Layout and solver equality | No finding. test_adaptive_iptw_exact.py:803–853 compares a copied column to a slice. fluctuation/mechanism.py:848–861 passes every arm-count-th column. Matching each stride class preserves exact propensity and epsilon comparisons for both arms. The guarded logit, expit and clipping at 729–746 support independent reconstruction. Keep the existing cross-layout relative check and nonzero witness. |
| 2. Offset Gram and linear term | No finding. test_atmle_streamed.py:98–159 and 180–203 use a weighted population scale even when residualizing by arm. Decimal group means project onto the same span because the second fixed column is binary. Exact binary conversion and the higher-precision comparison check the oracle independently of platform long double. Keep the tiny diagonal, row, raw and global controls. |
| 3. Partialled response | No finding. At 205–220 the dropped correction leaves the weighted fixed-direction residual exposed. The group coefficient is the inner product of m and r divided by the squared norm of m. Subtracting this component preserves the exact cross-product by orthogonality. Retain both the strict agreement bound and the larger mutation floor. |
| 4. Tie selection | No finding. At 266–290 the mutation operates before accumulation. estimators/atmle.py:2029–2046 adds fold losses then divides by total and takes the first minimum. Equal positive losses double exactly and divide by a power of two in the symmetric case. Mutating both second occurrences therefore survives aggregation. The original random and dense comparisons stay in place. |
| 5. Two-fold assembly | No finding. estimators/atmle.py:443–489 returns independent cross and linear arrays. At 583–597 integer indexing copies the selected square, so full can die before the solve. Subtraction holds selected, correction and result. |
| 6. Five-fold assembly | No finding. Deleting selected before normalization keeps the outer product and quotient within the same three-square peak. The zero-fixed-column branch transfers ownership without a second copy. Arithmetic and division order stay fixed. |
| 7. Ten-fold assembly | No finding. test_atmle_streamed.py:776–812 measures each problem separately above resident packed storage. The same lifetime argument applies to all exclusions and the full problem. Keep packed bytes, build limits and both assembly inequalities. A fourth full square breaches the upper limit. |
| 8. Deep survival | No finding. survival/_targeting.py:275–313, 559 and 833 gather by integer arrays along leading dimensions. The copied tail can receive the float64 product without touching broadcast inputs. Two gathers coexist in the multiply. The later multi-cause addition at 263–265 can gather another cause alongside factor and weighted, unchanged. test_continuous_survival_underflow.py:696–733 measures one cause and retains all four limits. Check both caller shapes and dtype before claiming neutrality. |
| 9. Full hazard hold | No finding. longitudinal/hazard.py:1100–1133 defines the hold via zero no-event mass and independently divided causes. Positive preceding survival makes zero survival informative. Exact cause comparisons guard against compensating errors and the equal-logit case pins exact unity. test_hazard_mtp.py:791 and 863–900 retain the input mask, truth, convergence and unheld score controls. |
| Theory, sources, scope and studies | No finding. No new estimand, identifying condition, influence curve, remainder, interval or external source claim. Only storage lifetimes change in production. No study design, evidence or gate changes. Require paired bitwise verification across all listed cases before asserting result neutrality. Stop on any movement as planned. |
| Plots, assessment, nuisances and docs | No finding. No new result, method, engine, family, target, option or support key. Plot, sweep, refutation, validation and sensitivity routes remain unchanged. No learner is added, selected, tracked or certified. No learner guidance changes. No page change identified. Keep the planned docs-impact review. |
| Open questions | None. No exemption, threshold reduction, skip or version pin is needed. |

## Verification

- In PowerShell, `Select-String -Path "$env:TEMP/X185-fast.log" -Pattern '^FAILED tests/unit/test_(adaptive_iptw_exact|atmle_streamed|continuous_survival_underflow|hazard_mtp)\.py'` identifies the solver, two moment tests, tie, three fold counts, deep memory and full-dose hold. Other modules are outside this review.
- `git diff --stat 83eda3346f6 HEAD -- src/cleverly/estimators/atmle.py src/cleverly/survival/_targeting.py src/cleverly/fluctuation/mechanism.py src/cleverly/longitudinal/hazard.py tests/unit/test_atmle_streamed.py tests/unit/test_hazard_mtp.py tests/unit/test_adaptive_iptw_exact.py tests/unit/test_continuous_survival_underflow.py` returned no changes.
- `git grep -ilw X185 -- 'docs/*.md' 'tests/*.py'` returned no matches.

## Findings

None.
