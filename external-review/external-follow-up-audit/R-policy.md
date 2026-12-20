# External follow-up audit findings

- Auditor: Codex, R historical recovery
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: none in this packet
- Machine: source review only. The GCP environment record will accompany execution.
- Time spent: preparation checkpoint, R

## Summary

The [assignment](briefs/R-policy.md) covers ten of the 17 blockers and majors in
X158–X162. Five scale checks and two simulation checks remain separate. There are
no execution results in this checkpoint. The [dispatcher](probes/R/policy.sh)
retrieves sources and the [driver](probes/R/policy.py) verifies the immutable Git
blob IDs below. The [earlier ledger](R.md) counts related test activity separately.

### Source history

Historical paths are relative to the plans root except for the two library samplers.
The dispatcher reads retained sources from its approved plans checkout with identical
blob checks. Earlier plans SHAs identify where those inputs were verified.

| row | revision | scope |
| --- | --- | --- |
| X158 | `3bb615df63d37ea975c8de770e0743183ced9d07` | Retained in `external-review/library-audit-2026-12-06/evidence/X158/probes` after 67d3d5be moved the evidence before closure 38ff934a. |
| X159 | `42bd97e279ee541610e2651f2a07c89757e949d7` | `rows/X159/probes`, parent of closure 8c9207de. |
| X159-F6 | `a7675c7567a3ab1f3e64c520adddd4bf93488b36` | `external-review/library-audit-2026-12-06/harness` at the finding commit. The three archived files still have identical blobs. |
| X161 | `ae78ed630063842123e283504b3d272c70344c41` | `rows/X161/probes`, parent of closure ea6d328a. |
| X162 | `90e70df234a0fdeb70d743d284a6d1c542a491e0` | `rows/X162/probes`, parent of closure e8b32435. |

| task | source stem | Git blob | selection |
| --- | --- | --- | --- |
| dosemsm | p10_labels | `d3568347900dc42e464baf23995ef51411bbed4b` | Lines 1–3 and 7–23, all eight fits. Print rows and limits directly. Omit the old checkout path and support-log side effects. |
| dosemsm | tests/studies/stratified_law | `223839954723c6844e79b49d23b586963fd96ddc` | Library pin, probability tables at 65–68. |
| dosemsm | tests/studies/stratified_alternating_law | `45dfc08cda71c828d61fbe0cc6615c1060c324ca` | Library pin, grid at 291, means and L2 sample at 312–335. These inputs agree with the original library 4e57880a. |
| floor | common | `a014e0ab861e63743b5021ffe91c0ed4ae4acec9` | Original dose law and learners. |
| floor | p15_floor | `e2f476fe0a9c38cbe8597c2d2b99757fbb23f17a` | Lines 1–58 and 64. Omit unrelated quadrature and multiplier settings. |
| ep, schedule, withheld | _law | `b06dba3372b5e6ee89f4b7aed75ad54d911dcb0b` | X159 helper including its binary and continuous outcomes. |
| ep | p04_ep_labels | `c76cee30f3c4c25f4647e94240052918dea29c7f` | All six settings, omit path insertion and print current reasons. |
| schedule | p13_schedule_label | `da1021c7e8ad5d8fceb19d7554a7289122220d8a` | Five original size rules without path insertion. Reuse 25–29 on two edited rules. |
| collision | p14_duplicate_terms | `74e8a5f278de637583b8221e5522a2c19615506f` | Full source with planted raw-column coefficient 1, plus renamed and binary variants. |
| withheld | data | `004dd2ce8158eb89e95024d7553e4c9f62f179c1` | Lines 1–163, 265–383, 445–451. Return the frame and design immediately, skipping independent simulation of reference means. |
| withheld | fuzzer | `c463e528af9ee7d77e4ae90a33ba6cdd989f5cf0` | Lines 49–236 and 312–339, `point-bin-bin / cate / drtmle / repeated_splits` alone. |
| withheld | learners | `181d06b7af1f27d0e1655ef7ea2d40f71a145a49` | Harness L0 and instrumentation for the two primary and two reduced regressions. |
| frozen | base | `f0d49b24350346e1a8cbaf1e6288575c6f1523bc` | X161 binary law and polynomial logistic learner. |
| frozen | p11_frozen | `d814e124f092d71126bb0889ca9d2ca2720746ae` | Both original fold settings and all reorderings. Add an in-process logistic fit counter and exact point differences. |
| derived | p02_labels | `09dc264db3f3bb8bbd44fb551d0383d9a223bf29` | Lines 1–53, then first block 55–79 at module scope. Reuse its fits for comparisons. |
| positivity | p08_positivity | `dd43d9dc1b65a289f19d7faa158c0c6e9713bbf5` | Whole probe. Also reuse the mediation branch alone for incremental fits. |

## Regression of earlier fixes

All entries below are expectations to assess on returned packets. A fit refusal needs
its actual reason inspected. A control without the intended signal leaves the comparison
inconclusive.

| earlier id | still reproduces? | close variant fails? | EFA id |
| --- | --- | --- | --- |
| X158-F1 | Awaiting dosemsm. The pinned T16.dose_identity and T16.dose_logit cite later calibration cells at n = 8,000, with additional readings at 2,000. A supported label alone cannot establish recurrence. | Compare each link with and without strata or cross-fitting. Only in-sample stratified fits should cite those rows. Check the limits for the five-bin logistic hazard used here. | — |
| X158-F7 | Awaiting floor. Zero and 30 should yield experimental pairs and bands, with unchanged point estimates. | Also just below 60. Defaults should retain interior support. Floors 200 and 1e9 should downgrade the newly low pairs. | — |
| X158-F8 | Awaiting floor. At interior doses, triweight and uniform should be experimental across pairs and band. | Compare default Epanechnikov, then uniform versus Epanechnikov on the same four doses at 200. | — |
| X159-F1 | Awaiting ep. The first five settings now have outcome rows in `estimators/ep.py:778–788`, including two from ep-outcome-types added after p04. Continuous log ratio should stay experimental. | Rescale the nonnegative outcome and bounds by 1/16. Compare with the binary log-ratio control. | — |
| X159-F3 | Awaiting schedule. Only the measured schedule should qualify. Fixed and callable five should agree and zero should flatten the curve. | Diverge at n = 1,500 alone, then at 2,000 alone. Each should lose support. | — |
| X159-F4 | Awaiting collision. Original p14 should refuse duplicate `a:b` before the fit. | Binary outcome should also refuse. Renaming the raw column `a.b` should preserve seven terms and its planted signal. | — |
| X159-F6 | Awaiting withheld. Check both report surfaces, two withheld coefficients and no split spread. | Compare one split, three repeats and a repeated standard TMLE with reported SEs. Harness specifies x002, finding text x1. Check x1 separately on the historical X159 law. | — |
| X161-F5 | Awaiting frozen. Same order must reproduce exactly and each reversal and shuffle must refuse with zero observed learner calls. | Mutate one W1 value. Separately remove the binding on a copy of the rule and expect a changed value on reversal. The fit counter covers only local sklearn logistic calls and needs positive controls. | — |
| X162-F1 | Awaiting derived. Natural, incremental and odds ratios, proportion mediated and squared effect should be experimental. Natural direct and block ratios should agree numerically. | Reverse the natural ratio and compare six pairs of result methods and shared functions. Binary interventional risk ratio is the supported control. | — |
| X162-F9 | Awaiting positivity. Severe overlap loss should warn on point and mediation fits. Check recorded warnings and summary. | Reduce the treatment slope from 4 to 0.4 and compare with the incremental fit on both frames. For incremental targeting inspect shares below the bound for h and r, with a warning above 5% for either. | — |

### Lead for independent review

The [mediation contract](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/mediation.md#learners-and-the-support-label)
at lines 386–391 limits support to measured derived quantities. The inference guide
at `docs/technical-reference/inference.md:642` names `smooth_contrast` in
`cleverly.inference.results`. Both that function and `ratio_contrast` appear in
the module's export list. Its lines 891 and 1654 apply the generic combination rule,
which checks named rows at `_support.py:290–310`. Mediation records can have no row.
The result-specific corrections at `estimators/mediation.py:524–528,579–597` may
therefore be missed by a direct call. Check support, point and interval on each pair
before deciding whether this is an incomplete X162-F1 fix. No verdict yet.

## Coverage

[Earlier outputs](runs/R/) already cover the X159-F4 declaration variants
`age:sex`, `age.sex` and `age:sex:site` in [variants.txt](runs/R/variants.txt).
The original p14 request reaches the public fit call with other data and names.
No completed historical fit in this slice was located. Do not repeat the test selectors
in [witnesses](runs/R/witnesses.tsv), [remaining](runs/R/remaining.tsv),
[focused](runs/R/focused.tsv) or [tail](runs/R/tail.tsv). In particular, the
X161-F5 original-order and reversed-row tests used 403 rows and one fold-rule
setting. The historical p11 uses 1,000 rows, both settings and four orderings.
The X159-F6 unit fit uses a different law. The X162-F9 unit witnesses use three folds
and separate component fixtures.

| excluded id | work outside this fixed-input assignment |
| --- | --- |
| X158-F2 | Continuous MSM spread vs SE and bias on coarse and fine grids, including `p06_cmsm.py oracle 42 8000 1.5,2.5,3.5`. |
| X158-F6 | Declared A1 coverage and paired one-step study, revision 9, 4,000 replicates per cell. |
| X158-F9 | Default dose curve and MSM at 100k × 100 and the 17-bin cells `R0-curve-direct-b17-mem` and `ladder-msm`. |
| X159-F5 | Interaction projection memory at 30 and 70 modifiers, `proj-inter30-R0` and `proj-inter70-R0`. |
| X160-F2 | Exposure ranking retention at 20 and 100 candidates, plus `p08_many_candidates`. Only blocker or major in X160. |
| X161-F1 | Learned-rule design retention, `L0-plugin-n300k` versus `L0-ate-n300k` and `p13_mem`. |
| X162-F2 | Natural mediation multi-mediator n ladder and 1M × 100 memory extrapolation. |

Reading the later T16 calibration claims does not rerun the original X158-F1
coverage calculations. No coverage or bias inference is possible from these fixed
frames. The binary X159-F4 variant keeps p14's n = 1,500 and thresholds its Y.
The separate review's n = 3,000 binary data were not supplied by p14.
