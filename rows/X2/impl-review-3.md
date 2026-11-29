# X2 PR 1 implementation review 3

**Verdict: merge after fixes.** All the fixes from review 2 hold, and each one fails under the mutation it targets. One sibling path was not fixed. The score assessment on a replicate fit takes its support from its own registry, which knows nothing about replicate designs, so it can read `supported`.

Counts: blocker 1, major 0, minor 0, nit 1.

Reviewed: `git diff 30e6cdeca..ef42973a6` (2 commits), against `impl-review-2.md` and its remediation table, `sources.md` and `sources-local.md`. The scratch scripts are in `/tmp/claude-0/x2implrev3/`. Each mutation was copied out with its sha256, restored, and its hash checked (`orig.sha`). The tree is clean at ef42973a6. `tests/unit/test_replicate_weights.py` passes (116 tests). `python -m tests.docs_impact --worktree --body-file rows/X2/pr-body.md` gives PASS.

## Previous findings

| finding | status | check |
| --- | --- | --- |
| M1 per-estimate floor | fixed | `support_for` (`_support.py:2161`) calls `replicate_below_floor(key, reference_df)` (`:580-607`). On a `"replicate"` key, an estimate whose `reference_df` is below 15 now carries the floor reason and reads experimental. Every replicate route passes the estimate's own df: `with_linearized` (`replicate.py:766`), `with_refit` (`:983`), the per-split `replicate_estimates` (`tmle.py:3990`), retarget (`tmle.py:6907`) and `stamp_inference` (`influence.py:791`). A withheld status passes `None`, so its point kind gets no floor reason, which is correct. **T20 fails under the old rule:** mutating `:2161` back to `key.dependence == "replicate_below_floor"` fails `test_t20_an_estimate_on_few_psus...` (`assert R in narrow.support.reason`, l. 1806). The other T20 tests still pass. |
| M1 inheritance (siblings) | fixed | On the T20 fit (`probe_siblings.py`), `reg[1]` (df 3) names the floor and `reg[0]` (df 29) does not. `contrast(reg[1]-reg[0])` (df 32) reads experimental with the floor reason, through `combine_support(kind="derived")` (`results.py:1392`). The `effect_curve` band reads experimental with the floor reason, through `band_support`, which combines the coefficients' supports (`base.py:1808`). With `cross_fit=True, repeats=3` and `strata="st"` (`probe_repeats.py`), `median_estimates` keeps the same per-estimate labels. Transforms keep the estimate's support (`results.py:810`). The tilt estimates are `UNCLASSIFIED`. `predict(interval=True)` carries no label, and it reads t(3) at both points, which is conservative. |
| minor 1 ν² correction witness | fixed | The mutation `variance = influence_variance(psi_nu2, data.cluster)` at `omitted_variable.py:2099` fails `test_t11b_the_plugin_nu2_correction_reads_the_replicate_variance` (`assert matched`, l. 1009). The test checks `len(seen) == 1` and calls `_apart`, so it is not vacuous. |
| minor 2 every repeat | fixed | The loop at `_support.py:674` runs over `plan.assignments`. Reading only the first repeat (`[:1]`) fails T9 at `[piled, balanced]` (l. 833). Reading only the last repeat (`[-1:]`) fails it at `[balanced, piled]` (l. 834). Both orders are pinned. |
| minor 3 K-R reach | fixed | The row and the Conditions bullet now state with-replacement PSUs, bounded n_h (C2) and L → ∞, matching `sources-local.md` (b), Theorems 3.3-3.5. Fay, the bootstrap and one-stratum JK1 are named as outside the theorems. |
| nit 1 (C2) | fixed | Section 4, as in `sources.md` l. 102. |
| nit 2 Kolenikov | fixed | Section 3.3 for eq. (13) and Section 3.4 for the linear case, as in `sources.md` §1. The 2/R term is marked as derived. |
| nit 3 JK1 | fixed | JK1 now gives the unstratified variance, and JKn the stratified one. |
| nit 4 jackknife and Ash | fixed | The page states the non-inferiority reading (99% lower end −0.07 against margin −0.03, `few_cluster_floor.py:76,81`). The claim from Ash is limited to Sections 1 and 2.1 (`sources-local.md` l. 14), on the page and in references.md. progress.md l. 155 strikes the old deviation. |

## Blocker

**B1. The score assessment on a replicate fit reads `supported`, citing clustered-row studies.**

- **Where.** `effect_curves.py:2026`. `score_assessment_support(**configuration)` reads only `weighted` and `clusters`, which come from `fewest_clusters(data.cluster)`. It has no replicate input. At `:2056-2058`, `replicate_estimates(estimates, data.replicates)` swaps in the replicate variance and t(design df), with no `support_of`. The label from the cluster-row registry is kept. `ScoreAssessment.status` (`:2063`) is likewise computed from codes that contain no replicate term.
- **The input that fails** (`probe_score.py 1`).
  - `_brr_frame(L=32, per=10)`, with `wt = 1` and the BRR columns as the bare multipliers.
  - Fit `TMLE(cross_fit=True)`. Its `ate` reads experimental on df 32, as every replicate row does.
  - `score_assessment(r, r.data, {"s": w1})` returns `status == "supported"`, and all three estimates read `supported`, "Validation studies measure this configuration: ... score-assessment-compositions (assess_clustered_4k)".
  - Those studies measured the cluster sandwich on t(J−2), not a BRR variance on t(32). With unit weights, the 64 PSUs count as one listed departure (clusters ≥ 40), so the label passes.
  - On weighted fits the label is experimental, but the reason says "takes a t(J-2) reference" when the reference is the design df.
- **Why a blocker.** A supported label for a configuration no study covers is an unsupported claim. It also bypasses the replicate tier and the new per-estimate floor rule entirely. A score curve that is non-zero on only a few PSUs would be stamped the same way.
- **Smallest fix.**
  - When `data.replicates is not None`, make both supports and `status` experimental with a replicate reason. For example, add a `replicate` key to `configuration` that `score_assessment_codes` and `score_assessment_support` turn into a reason such as "A replicate-weight design, which no score-assessment study measures". It should also say the reference is the design df.
  - Add a T11b or T20 case: the probe above, asserting `assessed.status == "experimental"` and that every estimate reads experimental.

## Nits

1. `_support.py:831`: the comment `#: The reason a replicate fit below ...` now also covers a single estimate. Write "a replicate fit or estimate below".

## Remediation (2026-11-29)

| finding | fixed or rejected | commit | reason |
| --- | --- | --- | --- |
| B1 score assessment reads `supported` on a replicate fit | fixed | 94e756ac5 | `score_assessment_codes` and `score_assessment_support` take `replicate=` (set from `data.replicates is not None`); it adds the `"replicate"` code ("a replicate-weight design: the interval reads the replicate variance on a t reference at the design degrees of freedom, which no study of the score assessment measures") in place of the cluster codes, which no composition lifts. The status and every estimate read experimental, and no reason says t(J-2). T11b fits the probe (L=32, wt=1, multipliers as columns, cross-fitted); forcing `replicate` to False fails it (`'supported' == 'experimental'`) |
| nit 1 `_support.py:831` comment | fixed | 94e756ac5 | "a replicate fit or estimate below" |
| sibling search | no further defect | none | Every other label source was checked. Effect-curve coefficients and bands go through `support_for` and `band_support`. The targeting curve and dose-response refuse replicates. Survival takes no replicate design, and `exposure_ranking` takes no `replicates=`. `ep_status` reads `clustered=True` from the PSU groups, so EP is always experimental on a replicate fit (with the reason "clusters"), and it has no interval |
