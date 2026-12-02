# X94 progress

## Current state

Handoff state, 2026-11-30 20:10 UTC. A successor can resume from this section and the branches alone.

- Status: claimed 2026-11-29 by the cloud thread "Deliver X94 PyTorch learners". Plan rev 3.7 (`rows/X94/plan.md`). Scope after Eric's 2026-11-30 decisions: (a) torch core, delivered (#927, trimmed by #934); K1 merged (#943); K2 merged (#953); (c) `LTMLE(joint_learner=TDTransformer())` with hooks, plus study S-c `deep-ltmle-crossfit`, in progress. MLP learners and part (b) are dropped.
- Code branches (cleverly-tmle):
  - `claude/x94-c` at 112d36211: C as reviewed, plus the S-c study code. The S-c pilot runs from this commit, and its runner commits the pilot parts here.
  - `claude/project-thread-uaoq5d` at a0a5d23de: `claude/x94-c` (112d36211) + main merged (712852681) + the joint site's `file_fit` under `keep_learners` (ebd38bc66, review `impl-review-c-keep.md`, no code findings) + its doc fixes. This is the newest C code. Before PR C, merge the pilot commits from `claude/x94-c` into it (or the reverse) and open PR C from one branch.
- Open runs: none. The S-c pilot finished 22:27 UTC 11-30 (thread "Run X94 Deep LTMLE pilot"); parts and provenance on `claude/x94-c` at b029fb1f; sizing report in project files `x94/sc-pilot-result/sizing-report.json`.
- Pilot result: verdict `extend` (next `--start 400 --draws 1200`). J (joint learner) plug-in SE ratio 1.08 to 1.16 on all six rows, each confirmed failing; K borderline on ate_t3, risk_always_t3 and risk_never_t5; X shift gates pass (coverage 1.0 on the 17 gated rows); 0 failed draws in every arm, K0 included; J g_error 0.084, c_error 0.012, q_error 0.09 to 0.15. Measured 165 CPU-s per draw (18 CPU-h), so the extension is about 55 CPU-h and the primary about 210.
- Extension done 04:00 UTC 12-01: all 40 parts (draws 0 to 1,599) on `claude/x94-c` at c29fc36ca, 0 failures in every arm. Declaration `diagnose` (project files `x94/sc-extension-result/sizing-report.json`). J's SE is 8 to 16% too large (coverage 0.954 to 0.964: conservative); K is calibrated. First-pass diagnosis: `rows/X94/sc-diagnosis.md`.
- Diagnosis (Eric chose it, 05:47 UTC 12-01) done from the saved draws (`rows/X94/sc-diagnosis.md`): J's mean SE is inflated by a right tail of draws with poorer network treatment and censoring heads (corr with g_error 0.27 to 0.47); the median SE is within 2 to 10% of the SD; no defect. Open for Eric: run a confirming arm (J with K's g learners, about 5 CPU-h at 400 draws) or declare J's interval conservative on this evidence. Non-study work (PR C, registration) is paused by Eric (11-30 22:39 UTC) except the release.
- Confirming run done 08:12 UTC 12-01 (`claude/x94-c` 0e2c6f01): JG (smooth fitted g) is as conservative as J (mean SE ratio 1.09 against 1.10), so the network heads are not the cause; the conservativeness is the plug-in IC variance under inconsistent sequential means with estimated g. Diagnosis closed: S-c declares J's interval conservative (coverage 0.954 to 0.964), K calibrated (`rows/X94/sc-diagnosis.md`). No compute is open.
- Paused by Eric (11-30 22:39 UTC, everything but the release and studies): the S-c registration and PR C. When unpaused: merge `claude/x94-c` (pilot, extension, confirm parts and scripts) with cleverly-tmle `claude/project-thread-uaoq5d` (joint-site keeping), register S-c with J "conservative", run `tests.docs_impact`, open PR C, admin-merge on green.
- Next steps, in order: (1) when Eric unpauses, finish S-c's declaration; (3) register S-c (rows in the validation grid, method-evidence page), with `python -m tests.docs_impact` before the PR; (4) open PR C, admin-merge on green as a merge commit; (5) fold the plan amendments below into the plan; (6) close the row and delete `claude/x94-c`, `claude/x94-sa-run` (cab70c7e1) and `claude/x94-sb-pilot` (70ab4d766), or ask Eric if the proxy refuses.

## 2026-12-02

- Pause lifted (Eric 12-02 00:41Z). New cloud thread "Ship PyTorch learners PR C (X94)" took the row.
- cleverly-tmle `claude/project-thread-3i7y6h` = `claude/project-thread-uaoq5d` + `claude/x94-c` + main (68e6b3eb). Conflicts: `validation/_interpretation.py` (joint head supplies an unset censoring learner when a joint learner is set, otherwise main's treatment-learner fallback) and `methods-learners.md` (main's "Choosing and checking learners" kept before the joint section). Targeted tests green (torch, seam, design, keep sites, provenance, evidence framework: 432 passed).
- Finding: under guide/studies.md's conservative rule (99% SE-ratio interval lower end at most 1.07), J at the declared R = 3,600 would read "defect suspect" on ate_t5 (pilot ratio 1.156) almost surely, and on ate_t3, risk_always_t5 with probability about 0.8 (projection from the 1,600 draws). No outcome of the declared run gives the default joint fit a green row. Mutation controls fire on every target (paired z 38 to 225).
- Open for Eric (decision card 12-02): (1, recommended) record the 1,600 draws as a checked diagnostic, joint fits stay experimental, open PR C without the declared run; (2) run the declared study under the current rule (~266 CPU-h); (3) declare J conservative without the 1.07 cap, then run; (4) hold PR C.

## 2026-11-30 (evening)

- K1 merged as cleverly-tmle #943 (merge eff19268a); review `impl-review-k1.md` (two blocking, fixed; re-review R1 fixed).
- K2 merged as #953 (merge 712852681); review `impl-review-k2.md` (no blocking; S1 constant-target filing and S2 widened 43-study replay done).
- C built on branch `claude/x94-c` (Eric approved the branch, card 17:53Z); review `impl-review-c.md` (two blocking test-strength gaps, fixed; re-review clean). Fold networks are not filed under `keep_learners` yet: C and K2 merged second adds the joint site's `file_fit` (plan 3.6), so PR C now owns it.
- S-c declared and design-reviewed (`design-review-sc.md`): at-target sizing R = 3,600, pilot 400 extended to 1,600 if the screen asks, primary 1,000, sharded driver. Measured 200 s per replicate; about 344 CPU-h in all. Eric chose to size the run after the pilot (card 15:27Z). Pilot brief: project files `x94/sc-pilot-brief.md`.
- Plan amendments to fold in at the next revision: the non-numeric covariate refusal is unreachable (drop the row); the module factory runs twice per fold; S-c cost and sizing as above.
- Joint-site keeping built on cleverly-tmle `claude/project-thread-uaoq5d` (ebd38bc66, a0a5d23de): each fold's `TDTransformer` is filed as `"joint"`, role `"joint_learner"`, under the fold it held out; the keep-sites gate now counts `fit_panel`. Review `impl-review-c-keep.md`: no code findings, two stale doc sentences fixed. Plans PR #1169 merged.

## 2026-12-02: part D (joint interval fix), thread "Fix joint learner interval width"

- Diagnosis `rows/X94/joint-interval-diagnosis.md`: J's wide SE hides a 0.29-0.50 SD remainder bias; network Q is weak on S-c's law; canonical dltmle no better; scripts in `rows/X94/joint-interval/`.
- Eric 12-02: default canonical (dltmle) unless findings say otherwise; ship both: canonical default plus opt-in improved fit (full-path targets, seed ensemble, stacked initial with the user's learners).
- Plan `rows/X94/plan-d.md` rev 2, Opus review + re-review: verdict implement (minors in its section 11).
- Next: implement on a branch from cleverly-tmle main once PR C merges; implementation review; S-d exploration screen, declaration, design review, timing, pilot brief.
- Implementation (cleverly-tmle `claude/project-thread-icanou`, 783af34b4): D1 `td_lambda`, D2 `n_networks`, D3 `LTMLE(joint_initial="stack")`, preset `TDTransformer.full_path_ensemble()`, docs (methods-learners.md, longitudinal-tmle.md). Tests: `test_torch_td_lambda.py`, `TestEnsemble`, `test_joint_stack.py` (22). Opus implementation review running (read-only).
- S-d exploration screen running: `rows/X94/joint-interval/screen_sd.py`, draws 0 to 3 on an exploration stream (sample seed 7,740,000 + rep), arms JI, JS (poly2 S), JS0. Next: review fixes, screen reading, S-d declaration + design review, timing, pilot brief to a runner.
