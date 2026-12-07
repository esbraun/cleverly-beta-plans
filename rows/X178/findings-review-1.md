# X178 findings review 1 (Opus, fresh subagent, 2026-12-07)

Summary of the reviewer's report and its remediation.

| item | review verdict | remediation |
| --- | --- | --- |
| F1 cache keys by repr | confirmed, major; evidence to tighten: the Series trigger is a column edited in its middle rows; lambda-address reuse not reproduced; 700-char sklearn cut not shown; `mechanism_learner` is a selecting C-TMLE path only; related: `_refute_checkpoint.config_key` keys a Series by repr | finding reworded; checkpoint path recorded and sent to X172 |
| F2 DR-TMLE E-value refits by default | confirmed, major; with CatBoost the no-flag `assess()` at n = 600 makes 3,000 CatBoost fits, about 65 min at n = 100,000 | cost added to the finding (`p15`) |
| F3 score rows in rescaled units | confirmed, major; `(mechanism)` and `(reduced)` rows share it; the false failure reaches `validate()` and `assess()`; the one-step witness is a solved fit (false alarm), the larger risk is the loose direction | added (`p12`, `p13`) |
| F4 `ValidationReport.report` | confirmed, minor | none needed |
| F5 failure-note denominator | confirmed, minor; class `label` | reclassed |
| F6 `DirectoryCheckpoint` | partly: CLAUDE.md is not a user promise; the raw `KeyError` is the minor | promise basis corrected |
| new: cache hands back mutable stored reports | minor | filed X178-F7 (`p14`) |
| gap (major): C6 R1 pending, no ladder, memory | | R1 cell, n ladder (`p11`), RSS growth in coverage and `rows/X143/audit-evidence-X178.md` |
| gap (major): C3 waved through | | `p10`: weights, clusters, 1 % treated, separation, near-constant outcome, string arms, dotted names |
| gap (major): T12 items without verdict | | owned by X179 (symbol map); recorded |
| gap (minor): P21, P26, P27, P3, P4, P9, P2 verdicts | | added |
| gap (minor): C2 path agreement | | `p10`: save/load, n_jobs |
| gap (minor): C4 fuzzer, warnings, planned_refits | | added |
| gap (minor): C5 too quick | | the nuisance note against the fit's status |
| nit: autosummary omissions | | nit for the minors PR |

## Repeat review (Opus, fresh subagent, 2026-12-07)

Every remediation row fixed; no blocker or major, so the loop ends after its minors and nits:
p12 printed only the rows that scale (now prints all), p14 lacked three of F7's facts (added;
F7 corrected to `ValueError`/`TypeError` and the cached-`validate` condition), the memory
verdict now says RSS growth and quotes the cells' peaks (raw numbers in `cells/`), the X143
evidence sentence on default reduced slots corrected, `p17` prints the near-constant outcome's
score, `p15` now counts a no-flag `assess()` and `p16` holds the CatBoost timings.
