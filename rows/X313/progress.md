# X313 progress

## Current state

**State.** Implementation phase. The clustered arm rule of plan section 2 is written, tested and documented, and two implementation reviews are closed. The study `clustered-arm-reference` (plan 5.1)
passed two design reviews with no blocker ([design-review.md](design-review.md)), all findings fixed, and is ready to run.

**Branches.** cleverly-tmle `claude/project-thread-751ciw` (the study runs on 4a5c1f63). It holds X318's branch, merged in. Take in main once X318 (#1300) merges.

**Open PRs.** None in cleverly-tmle. It opens when the Python studies have passed.

**Running jobs.** `clustered-arm-reference`, on the commit above ([study/brief.md](study/brief.md)): requested from the coordinator on 2026-12-24. Results go to `claude/x313-clustered-arm`, checkpoints to `claude/x313-clustered-arm-ckpt` here.

The first launch (d20c8782) stopped before any fit: the module lacked `PRIMARY_N`, and its configuration used a key the record owns, which would have stopped the run at the manifest, after the last fit. Both are fixed, and
`declared_run.declared` ran end to end at 40 fits a cell, twice, the second from its checkpoints. Lesson: run the declared driver itself at a small size before a brief is pinned; a smoke of the module's own functions does not reach these.

**Sizing pilot** ([study/sizing.txt](study/sizing.txt)), 20,000 fits a cell. The planned sizes stand: the predictive misses of all gates but the expected red sum to 0.003 against 0.10. The expected red (`below`, `site24` ATT, 0.935)
passes with probability 0.11.

**Departures from plan 5.1, approved by the design review.** `whole` on `site24` and `arms` on the `site` ATT are reported and not gated, because the pilot puts them at 1.07 and inside 0.98. `coverage_high` reads the kept fits, because a lost attempt
counted as a miss would hide over-coverage there.

**Finding to carry.** On `site` the ATT covers 0.924 at cluster counts of 3 or more (0.910 in [5, 8)), hidden by the average; the former rule is as short there. `siteu` ATT 0.931. The study declares it before the run, and F44 (d) takes it with the evidence page.
`docs/roadmap.md` F44 (d) says that the clustered ATT "already covered" under cluster assignment: correct it then.

**Found while implementing.** Case-control fits refuse repeats and two-phase fits refuse clusters, so those plan items cannot be reached. The former rule, rebuilt in the study as a control, gives the interval of b19edeba bit for bit on 120 fits.
A post-fit ratio after repeated splits now equals the fitted one, so it reads `supported` where the study scored the ratio.

**Open decisions.** One for Eric: may a descriptive label on 3% to 6% of the by-cluster fits of `ct_equal100` replace the 0.99 label bar, which closes the 0.2.12 exception (plan section 9, question 1)? Only the declaration of 5.2 needs the answer.
Questions 2 and 3 are settled as recommended, unless Eric says otherwise.

**Probes of plan 5.3** (200 replicates, former rule against new; [study/probe.py](study/probe.py), [study/compare.py](study/compare.py), [study/forecast.py](study/forecast.py)).

| study | reading |
| --- | --- |
| `clustered-tmle`, `mar-attributable-tmle`, `case-control-known-prevalence` | standard errors move by 1.2% at most, no verdict turns: stand |
| `score-assessment-compositions`, `adaptive-iptw`, `inverse-weight-calibration` | their clustered primary rows do not move: stand |
| `clustered-in-sample-tmle` | 90 of 135 cells move, no verdict turns: stands |
| `in-sample-design-width` | 27 cells move. The forecast red `names_width/whole_60` is false: its `covered` is an indicator of the reason text. Stands |
| `clustered-site-composition` | two new reds forecast, `in_sample-ey1` and `stacked-ey1` of `rare_equal__j26__reported_interval` (0.909 and 0.910 to 0.903): rerun, "invalidated". X238 owns that law |
| `few-cluster-arm-means`, `replicate-weight-tmle`, `refuter-sampled`, `few-cluster-adaptive-learners` | running |

**Revision X313 of `sparse-arm-support`** (plan 5.2). The code is on the branch. `RERUN` holds the 11 clustered cells and `DRTMLE_scale`; `carry` refits 20 replicates of each other cell against the F18 units, and
six cells tried so far agree bit for bit. `run` is blocked by `PENDING` until Eric answers question 1. The unused `CLUSTER_ARM_*` constants, `cluster_arm_allowance` and `ArmCount.varies_within_clusters` are deleted.
[sas/pilot.py](sas/pilot.py) sizes the revision and [sas/inputs.py](sas/inputs.py) writes its forecast inputs. The two tests of the committed record in `test_sparse_arm_support.py` stay red until the rerun is registered.
`ct_equal100` needs about 40,000 fits rather than 4,000: only 3% of its fits sit under the count floor, and the gates on each side of it read those.

**Next step.** Finish the pilot and the design review of that revision, and read the run of `clustered-arm-reference` against its declaration. Then the reruns of 5.3.
