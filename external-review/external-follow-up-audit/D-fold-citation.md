# D · Fold-evaluated CV-TMLE evidence

### D-013: A pooled CV-TMLE result cites a study that targets separately within each fold

- **Severity:** S3
- **Confidence:** confirmed
- **Lens:** seam
- **Area:** SUPPORT
- **Component:** Binary outcome, cross-fitted point TMLE with fold evaluation, T03.binary
- **Location:** `src/cleverly/_support_rows.py:376–390` adds `"fold-targeted-cvtmle"` to the evidence. `src/cleverly/_support.py:2031–2051,3502–3511` separates the two schemes and returns the row's citations.

**What is wrong.** The second source listed for T03.binary cannot substantiate the pooled update. The registry comment says that study also measured the fold-evaluated fit as its other leg. Both implementations in its binary comparison performed a targeting update inside each validation fold.

**Why it is wrong.** [The pooled study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/fold-evaluated-point-treatment-cv-tmle.md#L3-L14) uses one fluctuation and averages the resulting fold estimates. [The second study](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/method-evidence/fold-targeted-point-treatment-cv-tmle.md#L3-L20) tests T04 against zEpid. Fold evaluation is common to both constructions. The fitted updates differ.

**Reproduction.** At the library pin compare the two cases at `tests/studies/support_cases.py:508–527`. Both reference line 181 of `fold_targeted_cvtmle.py`. Only the T04 case supplies `targeting_scheme="fold"`. The default is pooled (`src/cleverly/estimators/tmle.py:1797`). Inspect the registered implementation and its positive property runs with

```bash
git grep -n 'targeting_scheme=' -- tests/studies/fold_targeted_cvtmle*.py
head -3 tests/canonical/zepid_cvtmle/summary.csv
head -3 tests/canonical/cvtmle_fold/summary.csv
```

**Observed and expected.** The first command finds the fold setting on the primary fit and both property entry points. Even the pooled negative control disables fold evaluation (`tests/studies/cvtmle_properties.py:88–99`). The second source reports binary ATE coverage .958125 for the fold-targeted fit and .9575 for zEpid. The separate pooled study gives .9525. These are recorded results for 1,600 replicates each. The [name match](runs/D-2/links.jsonl) succeeds because both studies use the scenario name `binary`. Only the pooled study should appear on T03.binary.

**Impact.** A reader can mistake the comparison with zEpid for independent validation of the pooled targeting update. The first citation still covers the construction. This is a provenance defect with no demonstrated error in the estimates.

**Suggested fix.** Remove the secondary citation and the mismatched case. Check both targeting and evaluation settings against the registered fits. Retain the T04 comparison.

**Related.** [X182-F2](../library-audit-2026-12-06/findings/X182-F2.md), incomplete citation fix. Changing the stem resolved the name lookup. EFA-040 concerns a different survival study.
