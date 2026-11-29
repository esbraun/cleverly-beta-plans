# X2 PR 1 implementation review 4

**Verdict: merge after fixes.** B1 is fixed. On a replicate fit the score assessment's status and every estimate now read experimental, with the `"replicate"` reason. The T11b test fails under the old code. The two findings below are minor and change no label.

Counts: blocker 0, major 0, minor 2, nit 1.

Reviewed: `git show 94e756ac5` against `impl-review-3.md` and its remediation table. The scratch scripts are in `/tmp/claude-0/x2implrev4/`. Each mutation of `effect_curves.py` was copied out with its sha256, restored, and its hash checked (`orig.sha`, OK). The tracked tree is clean. `test_replicate_weights.py` and `test_score_assessment_tmle.py` pass (203 tests). The doctests in `effect_curves.py`, ruff and mypy also pass, and `python -m tests.docs_impact --worktree --body-file rows/X2/pr-body.md` gives PASS.

## Previous findings

| finding | status | check |
| --- | --- | --- |
| B1 score assessment `supported` on a replicate fit | fixed | `score_assessment_codes` (`effect_curves.py:1218,1258-1265`) adds `"replicate"` and drops `clusters`/`few_clusters` when `replicate=True`. `"replicate"` is not a key of `SCORE_COMPOSITIONS_MEASURED` (`:1109-1125`), so it is never lifted. `_score_support` (`:1191`) then returns experimental and ignores the cluster composition, which `score_assessment_support` (`:1370-1381`) still appends to `entry`. `ScoreAssessment.status` and `status_reason` read the same codes (`:2080-2082`). **Mutations:** (a) `"replicate": False` at `:2041` fails T11b (`'supported' == 'experimental'`). (b) Flag `(False, "replicate")` at `:1263`, with the cluster codes still suppressed, also fails it. |
| B1 callers | correct | `score_assessment` is the only caller that sets `replicate=`, at `:2041` (`data.replicates is not None`). `study.py:6629` goes through it. The other direct callers of `score_assessment_codes` and `score_assessment_support` are unit tests without replicates, where the default `False` is right. |
| B1 "no reason says t(J-2)" | holds, not witnessed | At L=6 (12 PSUs, df 6; `probe_few.py 6`) no estimate's reason and no `status_reason` contains `t(J-2)`. The T11b test does not witness it, though. See minor 1. |
| nit 1 `_support.py:831` comment | fixed | "a replicate fit or estimate below". |
| sibling search (EP) | no defect | See nit 1. |

## Minor

**m1. The T11b assertion `"t(J-2)" not in ...` cannot fail at 64 PSUs.**

- **Where.** `tests/unit/test_replicate_weights.py:1013-1030`.
- **The input that fails.** Mutate `effect_curves.py:1258` to `clustered = clusters is not None`, which keeps the cluster codes next to `"replicate"`. T11b still passes. At 64 PSUs that only adds `clusters`, and its reason does not say t(J-2). On `_brr_frame(L=6)`, the same mutation makes every estimate and `status_reason` say "fewer than 40 clusters, where the interval takes a t(J-2) reference" (`probe_few.py 6`). That is the wrong-reason case the fix targets, and no test sees it.
- **Smallest fix.** Parametrize the test over `L in (6, 32)`, or add an L=6 case, and keep the `t(J-2)` assertion on each estimate and on `status_reason`.

**m2. The score assessment drops the per-estimate floor reason on a replicate fit below 15 df.**

- **Where.** `effect_curves.py:2074-2076`. `replicate_estimates(estimates, data.replicates)` is called without `support_of`, so `with_linearized` (`inference/replicate.py:766`) keeps the registry support and never consults `replicate_below_floor` (`_support.py:580-607`).
- **The input that fails** (`probe_few.py 6`). Use `_brr_frame(L=6)`, `wt = 1` and the BRR columns as multipliers, with `TMLE(cross_fit=True)`. The fit's `ate` (df 6) carries `REPLICATE_BELOW_FLOOR_REASON`. `score_assessment(...)`'s three estimates (df 6) read experimental, but only with the generic `"replicate"` reason, and do not name the floor. Review 3 M1 set the rule that every replicate route names the floor when an estimate's own df is below 15. This route does not. The label is still right.
- **Smallest fix.** In `built`, after `replicate_estimates`, append `_sentence(REPLICATE_BELOW_FLOOR_REASON)` to the support of each estimate whose `reference_df` is below `REPLICATE_DF_FLOOR`. Alternatively, add a `"replicate_below_floor"` score code chosen from the design df and per estimate. Add the L=6 case from m1 to assert it.

## Nit

1. **EP wording, judged not a defect.** `ep_status(clustered=data.cluster is not None)` (`estimators/ep.py:1891`) says "The EP curve with clusters is implemented and not measured by a study" on a replicate fit. The EP result is `inference_status="no_interval"` (`:1932`). The replicate variance never enters it, and the point estimate is the one on the PSU-clustered rows, so "clusters" is literally true, and the label (experimental) is right. Naming the replicate design would be clearer, but nothing is mislabelled. No change needed.

## Remediation (2026-11-29)

| finding | fixed or rejected | commit | reason |
| --- | --- | --- | --- |
| m1 the t(J-2) check cannot fail at 64 PSUs | fixed | 143c33e95 | T11b parametrized over L in (6, 32), with the t(J-2) check on each estimate and on `status_reason`. The mutation `clustered = clusters is not None` now fails the L=6 case |
| m2 the score assessment drops the floor reason | fixed | 143c33e95 | `built` appends `REPLICATE_BELOW_FLOOR_REASON` (label experimental) to each estimate whose `reference_df` is below `REPLICATE_DF_FLOOR`. T11b asserts the floor reason appears only at L=6 (df 6). Disabling the append fails it |
| nit 1 EP wording | left, as judged | none | the reviewer judged it not a defect |
