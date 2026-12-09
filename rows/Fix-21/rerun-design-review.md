# Fix-21 declared reruns: design review (Opus medium, 2026-12-09, main 7f92b9e2)

Reviewer: fresh Opus medium subagent of the thread "Land X182 findings and owed reruns". Scope:
the 10 moved studies of `tests/canonical/reruns-pending.md` other than
`learner_assessment_families` (law CS rerun handed to X132, coordinator 2026-12-09: X132 reruns
law CS after its Part C families PR merges, so one rerun covers both).

## Verdicts

| study | verdict |
| --- | --- |
| continuous_survival | rerun as declared, with X1 |
| continuous_survival_bootstrap | rerun as declared, with X1; registers after variance (X2) |
| continuous_survival_bootstrap_cross_fitted | rerun as declared, with X1 |
| continuous_survival_causes | rerun as declared; PR may update `MEASURED_CAUSES` (X3) |
| continuous_survival_concrete | rerun after a `run_phase` change that carries the R rows (C1) |
| continuous_survival_early_interval | rerun as declared; PR may flip `CURVE_T_*` (X3) |
| continuous_survival_functionals | rerun as declared, with X1 |
| continuous_survival_variance | rerun as declared, with X1; PR updates src constants (X3); registers first (X2) |
| continuous_time_longitudinal | rerun as declared; PR updates src constants (X3) |
| refuter_calibration_continuous_survival | resize first on paper (R1), then rerun with X1 |

No power cell or wrong-model control has its alternative after tau; targets are at or before the
last target time; truths come from the law. Seeds are `replicate_seed(STUDY, cell, r)`, so the
draws equal the pre-fix runs and old and new rows pair.

## Cross-study findings

- **X1 (blocker, mechanics).** Six composite manifests (continuous_survival, both bootstraps,
  functionals, variance, refuter) are in `underflow.INSTALLED`
  (`tests/studies/continuous_survival_underflow_rerun.py:1236-1245`) and validated as composites
  by `tests/unit/test_underflow_rerun.py:31-34`; a plain manifest fails there (:1959). The
  mutation test (:96) uses B1's composite; the receipt test (:103-118) uses variance's rows. Each
  remaining composite embeds the sha256 of `underflow-rerun-plan.json` (:1979-1983), so that file
  stays byte-identical until the last composite retires. Each rerun PR removes its slug from
  `INSTALLED`; the variance PR repoints the receipt test to a remaining composite; the PR that
  retires the last composite deletes the plan, the module and the test, and their
  `tests/tiers.py` and `tests/docs_map.py` entries.
- **X2 (major).** Variance's ship rule sets the default `variance="switched"` that every other
  study runs on (`test_continuous_survival_variance_design.py:199-212`). Register variance first;
  others may run in parallel but register only after variance's `ships` is confirmed true (20 of
  20 benefit rows pass and 0 harm rows fire in the committed `ship-rule.csv`, so a flip is
  unlikely). The bootstrap PR cites the refreshed `v4_in_sample` numbers.
- **X3 (major).** Src constants tied to committed readings (library code changes in the rerun
  PRs): variance `MEASURED_REL_SD`, `MEASURED_REL_SD_EARLY` (rel 1e-12), `MEASURED_N`, share
  floor, `IN_SAMPLE_N` (all v4 primary rows pass); longitudinal `LONGITUDINAL_REL_SD`,
  `_EVENT_SHARE`, `_FOLLOWERS`, `_PAST_CAP_SHARE`, `_BOUNDED_SHARE` exact, every floors row
  passes, `not jump_bound_acted` (else back to plan); causes `MEASURED_CAUSES` drops a count on a
  red row of a law; early_interval `CURVE_T_RISKS`, `CURVE_T_FUNCTIONALS` must equal the rerun's
  verdicts (`benefit_shipped` read -1.75e-5, CI [-6.3e-5, 2.8e-5]: a flip is possible; if it
  ships, check whether refuter and bootstrap read that reference before registering them).
- **X4 (minor).** Design tests stay green on stale pilots; PR bodies say pilots predate the fix
  (`family_regen/record.json` precedent).

## Per-study findings

- **R1 (major, refuter).** The README's rule (`README.md:44,50-58`) wants predictive family pass
  >= 0.90. The declared run's subset rejections 57, 48, 55, 52 of 599 against limit 68 give 0.90
  plug-in but 0.71 predictive (Jeffreys). Re-apply the rule with the 599 committed trials as the
  pilot: at the 0.1517 ceiling 800 trials give 0.85, **1,000 give 0.91 (limit 122)**, 1,200 give
  0.95. Cost about 26 -> 40 CPU-h. Power and placebo cells are fine.
- **C1 (major, concrete).** `run_phase`'s resume key (`run_phase.py:71-84`) has no code digest;
  R is skipped only if `SCRATCH/concrete.csv` exists (:180-186); `claim` refuses a non-empty
  scratch without `run.json` (:87-102); `publish` stamps `image_content` and versions from files
  a carry would lack. Add `--carry-reference <manifest sha256>` taking the R rows and failures
  from the committed artifacts, checking the pinned manifest (`00847e64...`), copying the
  committed `generated_with.reference` block marked "carried from <sha>"; or rerun R (31 CPU-h,
  Docker, local). New empty `--output` either way. P1a unmoved; P3 0.089 vs 0.2.
- **L1 (minor, longitudinal).** The pre-fix censoring fit was attenuated (0.36 vs truth 0.6), so
  the fix should help; declared counts defensible, no re-pilot. An exposed row that now passes is
  a finding; a non-exposed red has no route (`readings.py:636-650`) and fails the record.
- **E1 (nit, early_interval W2).** 122-168 censorings in [0.4, 0.77] per n = 1,000 draw remain;
  reword README and `law.py:13-19` (about 82% of administrative censorings now fall outside the
  fit).
- **B1 (minor, continuous_survival).** About 23.5 h on 4 cores, no shard flag: local, 8+ cores,
  or add sharding.
- Headroom on committed rows (gated primary rules): coverage 0.015-0.035 above 0.9, |bias CI| /
  margin 0.32-0.69, SE band 0.10-0.17. A few-percent shift cannot plausibly flip a gate in
  continuous_survival, causes, functionals or bootstrap.
