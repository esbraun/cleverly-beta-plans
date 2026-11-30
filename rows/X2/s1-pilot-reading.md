# X2 S1 `replicate-weight-tmle`: pilot reading

- **Pilot:** cleverly-tmle `283db93a3`. It ran on 4 cores from 02:21Z to 06:17Z, with one clean
  relaunch and no `pilot-failures.csv`.
- **Artifacts:** `claude/x2-s1-pilot` at `e863c1025`, merged into `claude/project-thread-xe2yph`.
- **Reading commit:** `9e1de8e96`.
- **Method:** the reading follows the declared route (`PILOT_ROUTE`) only. No declared rule changed
  after the pilot was seen.

## Verdict: clean, every gated cell `sized`

| check (declared route) | result |
| --- | --- |
| `diagnose`: a fit factor's 99% interval wholly outside its allowance | none of 41 arms (`outside_allowance` all False) |
| `extend`: an arm's centre SE above 1.25 times its cell's planned SE | none |
| withheld (R) refits against the one-sided 99% binomial allowance | 0 withheld in every (R) arm (allowance 12 at 400 draws, 43 at 2,000); every (R) type stays a declared positive |
| `power_fallback` / reporting-only arms | none; `POWER_FALLBACK_PASSES`, `G0_REPORTING_ONLY` empty, `STATED_FAMILY_FALSE_RED` None |
| levers (`pilot-levers.csv`) | all five met, so the levers stay as declared |
| control power (12 controls) | 1.0 each (needs 0.95) |
| G1 predictive pass (41 arms) | 1.0 at the sized counts |
| G0 predictive pass, weakest arm | A31m (R) Fay 0.979 |
| family's predictive false red | 0.0984 (ceiling 0.10) |

The post-pilot design check (`_check_the_committed_pilot`) recomputes all of these from the
committed files, and it passes. It covers:

- the oracle ratios, with one chunk recomputed from its seeds;
- the plan;
- the withheld table;
- the centres;
- the sizing, which equals `SIZED_REPLICATES`;
- the statuses;
- control power and levers;
- the budget;
- the shard ceilings;
- the manifest's pilot hashes.

## Sized R

| A15 | A31 | A63 | B15 | B31 | B63 | A31m | S3 | U | P |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 12,000 | 6,000 | 5,600 | 11,200 | 5,600 | 5,600 | 11,600 | 8,000 | 5,600 | 5,600 |

R0 stays at 3,200 and UW at 2,000. The counts are well below the plan's (A15 40,400, A31m 41,600):
the pilot's centre SEs are below the planned 0.004 to 0.006 in the A cells.

## Notes (not flags)

- **Fit factors.** All lie within 0.976 to 1.006. The lowest are A31m (R) Fay at 0.976 and (R) JKn
  at 0.978, both against a 0.04 allowance. Each lies over 6 SEs inside its allowance band.
- **Pilot-draw verdicts.** `pilot-summary.csv` marks 17 rows red on the pilot draws. These are
  verdicts at 400 to 2,000 draws, whose SE-ratio intervals are too wide for G0's band, and the
  declared route does not read them. The sizing reads the centres and their SEs instead.
- **Two test fixes the read exposed.** Neither moves a reading:
  - the committed-pilot check compared an oracle chunk's moments against a row of the union
    table, which carries other layouts' columns as missing;
  - the pilot's file list lacked `pilot-run.json`, which the hash check needs.

## Timing (pilot-measured)

- **Property phase.** 49.0 CPU-h at the sized counts. The heaviest cells are R0 at 6.6, A63 at 7.9,
  B63 at 6.2 and A31m at 5.7 CPU-h.
- **Primary.** 0.17 CPU-h.
- **Budget.** `BUDGET_CPU_HOURS` is 62: 1.25 times the measured 49.2 CPU-h, which is above the
  smoke-priced 60.4.
- **Throughput.** The pilot sustained about 3.6 CPU-h per wall hour on 4 cores, counting its
  relaunch downtime.
- **Plan.** One runner would need about 13.5 h plus setup, so the run keeps two shards, rebalanced
  by cell to 24.6 and 24.4 CPU-h. That is about 6.75 h of run each.
- The brief is `s1-run-brief.md`.
