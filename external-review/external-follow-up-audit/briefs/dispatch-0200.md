# GCP dispatch inventory · December 20, 02:00 Pacific

This is a point-in-time recovery index for the [handoff](../handoff.md). It does not grant launch or retry authority. Read the corresponding brief and independent release first. The first three records were running at the snapshot. The rest had launcher previews and no committed wave files. Row order is for identification only. Check current branch deposits and all private prefixes before acting. A missing wave file cannot prove an attempt never started. Superseding releases take precedence. Commands with fresh SHA requirements, postprocessing, conditional releases and additional work still under design are outside this inventory.

One fresh worker per assignment, eight vCPU and 32 GiB, via the budget-controlled launcher. The attempt name under the private artifact root is `study-<launcher label>-s1-of-1`. Check spend, total hours, prefix, live fleet and expiry before each launch. At most three such workers within 24 vCPU. Use the checkout and exact setup from each brief, library pin `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`. In the audit directory the command structure is `bash briefs/short.sh JOB REV ARGS`, with exceptions below. Budget arguments still require setup time checks. Source subsets for historical probes and command timeouts are material.

- Twins uses `briefs/wave.sh`.
- Band-rank production uses [the hard outer timeout](G-band-release.md). The reader is a separate release.
- Monitor all jobs in foreground through completion. Reconcile remote hashes, each expected stage including controls, status and stderr, memory and surviving processes. Preserve partials and push verified deposits to `external/follow-up-audit-2026-12-19` throughout. Check worker and disk retirement. After interruption resume only through each brief's recovery procedure.

| Launcher label | Hours | Job | Plans revision | Remaining arguments |
| --- | ---: | --- | --- | --- |
| `efa-rmain-dose-confirm-a4-a` | 7 | `rmain-dose-confirm-a4-a` | `9cd9868c5b4e270359dd25323c74a84317434d9c` | `24700 84 targets=5 a4` |
| `efa-dec19-scale2-learn-edge-n` | 4 | `scale2-learn-edge-n` | `7e0267e083acc398bddefe60ebeedbb06c3ce54e` | `13800` |
| `efa-dec19-b2-wide-c` | 4 | `b2-wide-c` | `06c28e4d6f25a563613bf54394dd81fdb3116998` | `13900 1000000 ate,ep,rule,gain,rank` |
| `efa-dec19-contrast-review` | 1 | `contrast-review` | `3b81765e9029ae4538904b7683f6dccc1543354f` | — |
| `efa-dec19-derived-review` | 1 | `derived-review` | `d39911d5f5c526d6ae8e4cd163270ec8a75b5501` | — |
| `efa-a-availability-recovery` | 1 | `a-availability-recovery` | `aa47543000858005f5fe14fbd7229931c2eda166` | — |
| `efa-dec19-postfit-panel` | 1 | `postfit-panel` | `3b81765e9029ae4538904b7683f6dccc1543354f` | — |
| `efa-dec19-support-full` | 1 | `support-full` | `17bcf91ce17d1663dcf62d0f80755703b774a18b` | — |
| `efa-dec19-derivative-review` | 1 | `derivative-review` | `17bcf91ce17d1663dcf62d0f80755703b774a18b` | — |
| `efa-dec19-support-guard-review` | 1 | `support-guard-review` | `398b23ee08853b9ed2c6e1aa4555f5ffda0c542d` | — |
| `efa-dec19-support-ledger` | 1 | `support-ledger` | `f2598d7724ccb8f143454834341f953c40c69966` | — |
| `efa-rmain-gband-primary-p0` | 2 | `rmain-gband-primary-p0` | `83b6258843cb6f82e8f94d73522afc02c7c37b90` | `PJ1 0 1250 both` |
| `efa-rmain-gband-primary-l0` | 2 | `rmain-gband-primary-l0` | `83b6258843cb6f82e8f94d73522afc02c7c37b90` | `LJ1 0 625 both` |
| `efa-rmain-gband-primary-l1` | 2 | `rmain-gband-primary-l1` | `83b6258843cb6f82e8f94d73522afc02c7c37b90` | `LJ1 625 1250 both` |
| `efa-rmain-dose-confirm-ctr-a` | 4 | `rmain-dose-confirm-contrast-a` | `9cd9868c5b4e270359dd25323c74a84317434d9c` | `13900 84 targets=7,12 contrast` |
| `efa-dec19-scale-post-smoke` | 2 | `scale-post-smoke` | `2b1df93d1b2ecfddcb53a351298dcab71af63505` | `6700` |
| `efa-dec19-scale-buffer` | 1 | `scale-buffer` | `d02d989859b7b47ea657a43d3c1d84b41554a38a` | — |
| `efa-dec19-scale-threads` | 1 | `scale-threads` | `6cc1456ff2aea886c9188cd53705f36ab82b5ecc` | — |
| `efa-dec19-scale2-learn-edge-p` | 5 | `scale2-learn-edge-p` | `7e0267e083acc398bddefe60ebeedbb06c3ce54e` | `17400` |
| `efa-dec19-scale2-learn-joint` | 5 | `scale2-learn-joint` | `7e0267e083acc398bddefe60ebeedbb06c3ce54e` | `17400` |
| `efa-dec19-r-cluster-fold` | 1 | `r-cluster-fold` | `cf92cb82320e713d6950d8f5bf884b74cd15d152` | — |
| `efa-dec19-rcomp-a` | 1 | `rcomp-a` | `d5632673c2085290beda8a86395aacc6a66c12ba` | `all` |
| `efa-dec19-historical-a` | 2 | `historical-a` | `fc095021685c7a41b22f26bcd05e486a48ed9403` | `f2,f11,f12,p07,p07v,p09,p09v,p16,p16v,quick,map,shift` |
| `efa-dec19-odds-a` | 2 | `odds-a` | `8b1c4b0689abb9cf54583c1a2bf90366612942a1` | `odds-plus` |
| `efa-dec19-long-all` | 2 | `long-all` | `aafd64606630fabbc2c7f0a25ada24eee5810dc2` | `categories,views,separate,hazard,classes,trim,identity,bca,blip,control,placebo,keys` |
| `efa-dec19-finalslice-all` | 2 | `finalslice-all` | `0feb96db17612c3aeb6f8e451db7b075c64a2fa2` | `bands,gamma,tips,cache,units,propensity,missing,walk,clusters,assessment` |
| `efa-dec19-twins` | 3 | `twins` | `396752ff9a78a29ccd0fa7986dff0f5ac9d06336` | — |
| `efa-dec19-res-early-fixed` | 1 | `res-early-fixed` | `418d5715d59ff8f35f7aecdbc266e605ee5564fc` | `fixed` |
| `efa-dec19-rmid-fixed-a` | 2 | `rmid-fixed-a` | `251857bbd2d5599d0267abddac1e5afbc23a1aac` | `all` |
| `efa-dec19-rmid-choice-a` | 2 | `rmid-choice-a` | `251857bbd2d5599d0267abddac1e5afbc23a1aac` | `all` |
| `efa-dec19-rmid-panel-a` | 2 | `rmid-panel-a` | `251857bbd2d5599d0267abddac1e5afbc23a1aac` | `all` |
| `efa-dec19-rmid-deep-a` | 1 | `rmid-deep-a` | `251857bbd2d5599d0267abddac1e5afbc23a1aac` | `all` |
| `efa-dec19-rmid-cat-a` | 1 | `rmid-cat-a` | `251857bbd2d5599d0267abddac1e5afbc23a1aac` | `all` |
| `efa-dec19-rmid-hazard-a` | 2 | `rmid-hazard-a` | `251857bbd2d5599d0267abddac1e5afbc23a1aac` | `all` |
| `efa-dec19-rmid-walk-a` | 2 | `rmid-walk-a` | `251857bbd2d5599d0267abddac1e5afbc23a1aac` | `all` |
| `efa-dec19-rmid-visits-a` | 2 | `rmid-visits-a` | `251857bbd2d5599d0267abddac1e5afbc23a1aac` | `all` |
| `efa-dec19-res-late-pilot` | 2 | `res-late-pilot` | `db760b518e46c8fb0bcacce3fed314d5244ab0ec` | `all` |
