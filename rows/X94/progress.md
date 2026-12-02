# X94 part D progress (joint-learner interval fix)

X94 parts (a) to (c) closed 2026-12-02 (archive/INDEX.md; full history in git at c4e2ef2). Part D
reopens the row for the opt-in improved joint fit and study S-d; plan `plan-d.md`.

## 2026-12-02: part D (joint interval fix), thread "Fix joint learner interval width"

- Diagnosis `rows/X94/joint-interval-diagnosis.md`: J's wide SE hides a 0.29-0.50 SD remainder bias; network Q is weak on S-c's law; canonical dltmle no better; scripts in `rows/X94/joint-interval/`.
- Eric 12-02: default canonical (dltmle) unless findings say otherwise; ship both: canonical default plus opt-in improved fit (full-path targets, seed ensemble, stacked initial with the user's learners).
- Plan `rows/X94/plan-d.md` rev 2, Opus review + re-review: verdict implement (minors in its section 11).
- Next: implement on a branch from cleverly-tmle main once PR C merges; implementation review; S-d exploration screen, declaration, design review, timing, pilot brief.
- Implementation (cleverly-tmle `claude/project-thread-icanou`, 783af34b4): D1 `td_lambda`, D2 `n_networks`, D3 `LTMLE(joint_initial="stack")`, preset `TDTransformer.full_path_ensemble()`, docs (methods-learners.md, longitudinal-tmle.md). Tests: `test_torch_td_lambda.py`, `TestEnsemble`, `test_joint_stack.py` (22). Opus implementation review running (read-only).
- S-d exploration screen running: `rows/X94/joint-interval/screen_sd.py`, draws 0 to 3 on an exploration stream (sample seed 7,740,000 + rep), arms JI, JS (poly2 S), JS0. Next: review fixes, screen reading, S-d declaration + design review, timing, pilot brief to a runner.
- 05:2x: review fixes pushed (47781b8ed). Screen read (`sd-screen.md`): JS cuts Q RMSE 25% vs JI; S library fixed to poly2 in (W, L_t). S-d harness on cleverly-tmle at 0537d6f46 (`tests/studies/deep_ltmle_stack.py`, `_pilot.py`, design tests; smoke n=600 in `joint-interval/screen/smoke_sd_n600.txt`). Running: Opus design review of S-d; single-thread timing of one n=2000 draw. Default library inside S: 380 CPU-s per fit at n=2000 vs 0.5 for poly2. Next: design-review fixes, brief, pilot via a runner.
