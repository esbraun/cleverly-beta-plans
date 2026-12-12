<!-- claude-projects-attribution: {"github_login":"esbraun"} -->
_Requested by **Eric** · [project thread](https://claude.ai/code/project/chan_01SGEzGjUnRawkmyRzYxJfL9?thread=cmsg_01SGEzGjUnRawkmyRzYxJfL9LRzpN12nhHrnXrgCw4NnaK)_

## What this changes

Audit finding X158-F6 (major): the kernel-smoothed dose-response TMLE under-covered at low Kish support (0.76 to 0.90 at `supported` alarm pairs). Read `src/cleverly/dose_response.py` first.

- **Part A, weighted fluctuation.** Each pair's fluctuation uses the bounded covariate w(a) with weights 1/ĝ normalised to mean 1, which solves the same score as the unweighted clever covariate. The curve's standard error is read from the centred initial-Q residual.
- **Vanishing score-weight cap (`cap_score_weight`, τ = 1).** The npcausal regeneration found that one tail row with ĝ 30 to 100 times too small could set ε alone (about 1% of replications, 2 red SE cells). Per pair and stratum, a row is clipped only when its ωH² exceeds the sum over all smaller rows, in both the score and the IC, so the cap vanishes as n grows. `PairSupport.capped_rows` and `DoseResponseSupportReport.capped_pairs` report it. Eric chose this on a decision card (12-11).
- **Part B, node-Kish `supported` floor 60.** A pair is `supported` only when its node Kish size and its window row count reach 60. An acceptance study (60,000 fits, rules Eric approved: screen plus Bonferroni bands) accepted 60. A scan confirmed the cap moves no acceptance label.
- **Continuous MSM IC on the initial-Q residual.** Discrete MSMs keep Y − Q*. The MSM path is not capped.

## Evidence

Studies regenerated (Python, declared runs):
- `dose-response` at `d04af48c`: 27 of 27 primary rows, 7 of 7 property cells; coverage 0.927 to 0.960, SE ratios 0.96 to 1.05; targeting gain 3.42 / 2.57 efficient SEs (floor 1.5). `band_rerun.REGENERATED["dose-response"]` moves to `d04af48c`.
- `dose-response-npcausal` at `d04af48c` (full run with the R reference): 12 of 12 performance rows pass, all six paired rows conclude equivalent (cleverly SE ratios 1.016 to 1.034; at h = 2, a = 3.5 the calibration excess bound is 0.0207 and the worst-case failure slack 0.0166).
- `canonical-stratified-incremental-msm` at `f8b0f0e9`: all 32 dose cells calibrated.

Opus medium reviews: plan, acceptance-study design, implementation (twice, including the cap), npcausal triage. Targeted tests only in the cloud (dose-response, fluctuation, tiles, npcausal design, red-cell ledger, regenerated routes, provenance); CI runs the full suite.

## Shared-test edits (pre-approved; noted per project rules)

- `tests/studies/evidence/red_cells.py`: the `X93-failure-worst-case` owner entry is removed because its only row (npcausal paired h = 2, a = 3.5) now concludes equivalent. The owner stays in the roadmap as "none since the regeneration after X158-F6", as `X93-upper-dose-calibration` does.
- `tests/unit/test_dose_response_npcausal_design.py`: the post-run worst-case signature (`POST_RUN_WORST_CASE`) and its mutation test are removed, since no row uses it; a worst-case-only red is now not admitted (`test_a_worst_case_only_red_is_not_admitted`). No margin, gate or seed changed.
- `tests/unit/test_red_cell_ledger.py`: the accounted-verdict test becomes a synthetic witness (a broken gate still withdraws the conclusion) because no committed row is withdrawn by its gate any more.

## Docs

Updated: `docs/technical-reference/dose-response.md`, `method-evidence/dose-response.md`, `method-evidence/dose-response-npcausal.md`, `method-evidence/red-cells.md` (generated), `msm-projections.md`, `docs/roadmap.md`, the dose-response tutorial.

Docs-waiver: docs/technical-reference/point-treatment-tmle.md: the TMLE change only passes the continuous-dose MSM's initial-Q residual to the target; the curve's IC is documented in msm-projections.md, updated here, and this page links there
Docs-waiver: inverse_sum: parameter of the internal node_kish helper, not a public name; the floor is documented in dose-response.md
Docs-waiver: msm_initial: field of the internal TargetContext dataclass, not user-facing
Docs-waiver: w_nodes: parameter of the internal fluctuation helpers, not a public name
Docs-waiver: w_obs: parameter of the internal fluctuation helpers, not a public name
Docs-waiver: docs/user-guide/assessment.md: the change only drops the word "provisional" from the dose-support row's floor text; the page never mentions the dose support floor or its status

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_015s36CkWSXfXoxGQLAoZpt9
