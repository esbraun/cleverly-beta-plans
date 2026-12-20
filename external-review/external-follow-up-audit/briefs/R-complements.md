# R · Archived complements for X165-F1, X172-F10 and X175-F1

**Hold for independent review and coordinator release.** Four fixed-input probes. No statistical study, performance comparison, verdict on coverage or power, or repeated sampling. The original cases use archived data generation and fitting calls. New controls use the same fits where possible.

## Assignment

Use [short.sh](short.sh) with case arm `rcomp-*) source probes/R/complements/run.sh ;;` on one idle 8 vCPU, 32 GiB Linux worker with a one-hour expiry. Follow the [VM guide](../../../guide/study-vm.md) and [handoff](../handoff.md). Only the coordinator releases a reviewed, full plans SHA as REV. From `external-review/external-follow-up-audit` in a clean detached checkout of REV run

```bash
bash briefs/short.sh rcomp-a "$REV" all
```

Only the audit directory in plans and `src` in the library cone are needed. The [dispatcher](../probes/R/complements/run.sh) uses the existing locked dev install, Python 3.13, read-only library `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, native pools limited to one, and one fresh isolated process per task. It checks the checkout and each probe verifies its import path. Expect seconds to a few minutes each. Ordered caps total 1,320 s. Require at least 3 GiB available throughout and the cap plus 240 s remaining before shell elapsed time 3,300 s. Check the lease separately.

## Inputs and interpretation

1. [binary](../probes/R/complements/binary.py), 180 s. X165-F1 p03c, n=600, seed 0, binary Y, two folds, logistic learners. In the altered panel A1=1 implies A2=1. Keep W1 in both blips. Compare excluding and including A1 in blip two. Expect the latter to refuse explicitly for insufficient variation. Restore only A2 from the original panel as a positive control with the A1 term. Inspect the cell counts, status, warnings and coefficients on every return. The W1-only request lacks the specific unidentified A1 coefficient. Its own warning or refusal needs separate interpretation. This complements [Gaussian p03d and shifted coding](../R-continuation.md). The binary route changes several dimensions relative to p03d. No three-level p08, repeated sampling or new EFA-016 confirmation.
2. [point](../probes/R/complements/point.py), 240 s. X172-F10 p14, n=2,000, frame seed 4, fit 1, refute 0. In sample and cross-fitted, try W1 and 2W1−W3. Preserve the cross-fit-only declared outcome bounds. Also try a constant on each p14 fit (X172-F6b mechanism only, not its original p04 data). Expect explicit degeneracy refusals with no Wald test. The planted input W1 + 2A + independent standard normal noise (seed 172) should yield a positive contrast near 2 and a finite statistic on both fits.
3. [strata](../probes/R/complements/strata.py), 240 s. X175-F1 p07, guide_fit n=1,000, data, fit and benchmark seed 1. S indicates W3 > 0. Retain W1 benchmark for ATE and ATE in S=1. Change only the selected stratum to S=0. Expect the requested key and finite short-fit psi, nu² and sigma² equal to the separate short fit without W1 (relative tolerance 1e−11 and absolute 1e−12 as in [continuation](../probes/R/continuation_routes.py)). Substituting marginal psi should break the stratum comparison. Inspect the capability row and omitted-confounding bound separately. No full p06 family sweep.
4. [offers](../probes/R/complements/offers.py), 660 s. X172-F10 sequential offers, 20,000 customers, seed 1000. Keep all five plans, logged treatment probabilities, no cross-fitting, fit seed 42 and default-kind refutation seed 0 for discount vs none. The exact adjusted tenure control should refuse by name. On the same fit change only the control vector to tenure + twice the first-week discount indicator + independent standard normal noise (seed 173). Check both first-week groups are present, a positive contrast near 2 and a finite statistic. Both planted comparisons intentionally encode treatment. They demonstrate a working channel for a nonzero contrast. No claim about a valid negative control or a p-value cutoff. [EFA-012](../G.md) uses different data.

A named refusal must match the intended guard. Inspect every returned report and exception, including stderr. An unrelated refusal, absent positive control or ineffective substitution leaves that comparison inconclusive. The probes record library exceptions for interpretation. Exit zero proves only that the transcript was written.

## Provenance

The probes embed the following original statements. Blob IDs are from the plans Git objects, before local line-ending conversion. No historical file or library test needs execution to supply them. Changes are limited to inlining helpers, removing unused imports and notebook displays, omitting one repeated call, logging, exception handling and the controls specified above.

| Task | Source and selected lines | Git blob |
| --- | --- | --- |
| binary | [p03c](../../library-audit-2026-12-06/evidence/X165/probes/p03c_snmm_positivity.py) 2–19. Skip 20–24, a duplicate fit and introspection | `da0e0e81fde4cfe5dce4e1d0f6c745bc0344e678` |
| point | X172 probes/_common.py 2, 4–19 | `a14ca48fcae27d3fe5bb33d9f62c0896ce33d48c` |
| point | X172 probes/p14_nco_adjusted.py 4–15 | `e0d4189504a2d14e3f5aa911bf9940d2610f6e07` |
| offers | X172 repros/f10_nco_adjusted_covariate.py 2, 5, 12, 18–20, 29, 44, 46–48, 54–93, 95, 99–109, 134–138. Omit explanatory comments | `d1a36bd3287b6c083f2005d203d8728d458b22e6` |
| strata | X175 probes/_common.py 2–15 | `eb838e7057de238b9100b5bf20a7ca3cd662ea10` |
| strata | X175 probes/p07_stratum_benchmark.py 6–17 | `4b880173319189fcec82b2a4a98f9585fbb00b6d` |

X172 paths are relative to `rows/X172/` at `366f4a39b79badc6b0116e4f7b9329a54612e68a`. X175 paths are relative to `rows/X175/` at `38b2c9ee0a3216efd9d1e6171be9ecc8c4bf1a51`. Keep earlier G and R results unchanged. No previously started probe is assigned here.

## Monitoring, output and recovery

Keep the runner session active with foreground sleep-and-check polling every few minutes through completion, including after restarts. Never end a turn mid-run. Back up environment and each rc-TASK packet immediately via short.sh. Coordinator verifies SHA-256, identity and contents and commits and pushes each checkpoint and partial to the audit branch. Preserve `runs/wave-rcomp-a.txt` and `runs/R-complements/TASK.{jsonl,stderr,status,time}`. The jsonl suffix follows the launcher convention. These are text transcripts, each with begin and end markers. Confirm worker and disk removal.

On interruption, cap, missing marker or failed status stop and inventory branch, private packets and worker logs. Preserve all partials. No reruns of started tasks, including ones without a complete packet. After coordinator review only, resume untouched tasks on a fresh worker at the same REV using a new rcomp- suffix and a comma-separated list of unstarted task names instead of all. The runner makes no changes to inputs, code or decisions.
