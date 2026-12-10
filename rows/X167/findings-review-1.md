# X167 findings review 1

Reviewer: fresh Opus 5.5 medium subagent, 2026-12-10, at pinned cleverly-tmle 4b50873d. Verdict: not clean.
The reviewer's scratch scripts were in /tmp/x167rev/ (thread container only).

1. **must-fix, F1 attribution.** `panel_tokens` keeps one padded array, not two: the
   `np.where` at joint.py:306 is a transient (0.30 GB at n=5k). The finding's claim that the
   training loop stays under 0.15 GB was unmeasured: p06 wrapped `_run_train_fn`, which the
   default path does not call. Wrapping `transformer.train` shows the loop adds 0.47 GB and
   reaches the same peak as `_fit_tensors` (1.51 GB at n=3000, 4 folds). Missed contributors:
   `tokens.subset(train)` copies per fold (joint.py:390-413), and every epoch evaluates the full
   observed and counterfactual tensors unbatched (_core.py:1023-1028, :1069-1075). Blocker
   stands (about 39 GB at R0).
2. **must-fix, n_jobs memory.** Section 4 asks for an n_jobs=4 cell; none was run. Measured
   peak RSS summed over parent and workers with n_jobs=4: 2.85 GB at n=600, 6.02 GB at 3k,
   10.03 GB at 6k, against 1.33 GB at 3k and 2.31 GB at 6k with one job: about 1.33 GB per 1k
   rows against 0.38. `_memory_guard.py` has no joint worker term, which also contradicts the
   guard promise in the LTMLE docs.
3. **should-fix, F2 is a label finding.** Known dynamic rules are admitted too
   (`refuse_joint_plans`, joint.py:1013-1038): "treat while L>0" against never treat (5 nodes,
   censored, n=1500) reads `supported` though G68 measured only always and never. Reclass to
   label; keep minor pending X182's evidence rule, promote if X182 requires matching evidence.
   Add a rule witness; the docs fix must name rules (methods-learners.md:939,
   longitudinal-estimators.md:36).
4. **must-fix, R1 time class.** Default network, 2 folds, one thread: 20 s at n=1500, 87 s at
   n=6000, about linear. Extrapolated to 10 folds at 100k: about 3 to 4.5 h; `full_path_ensemble`
   (5 networks) about 15 to 22 h. The harness books network time as overhead
   (learner_seconds 0). Run a default-network ladder and one ensemble cell; file a time major if
   over 4 h with no up-front cost statement.
5. **should-fix, coverage.** One-node agreement (seam law, 9 seeds): joint ATE mean +0.0007
   against truth +0.0173, bias -0.017 (about 1 SE, about 5 MC SE), below the 0.1 outcome-SD
   alarm; joint minus shipped LTMLE negative on all 5 matched seeds; record pass with note.
   keep_learners True and False agree. C3 lacks weights, labels, ids and a 1000-level
   categorical (a width multiplier of F1). Device verdict should be n/a (no GPU tested).
   TMLE vs one-step and the invariance probes need explicit verdicts.
6. note: severities otherwise right; no duplicates in findings/.
7. note: no privacy or secret content.
