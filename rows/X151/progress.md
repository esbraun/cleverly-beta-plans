# X151 progress

## Current state

### 2026-12-22 02:15Z (handoff note)

- **Step 7 is running on GCP** at RUN `0d99f070`, after Eric's go on 12-21 20:03Z. Shards 2, 3 and
  4 are in the SL block with no errors, and shard 1 follows them; the result is expected about
  07:15Z. Run log: `fixes/F18/step6/declaration.md` section 8.1.
- **Implementation review of the library change:** `fixes/F18/step8/impl-review-1.md`, one blocker
  (calibration in the first pass of a cross-fitted two-phase fit moves the estimate) and one major
  (stratum support counts). Neither touches a study cell. The fixes, the merge of main and the
  docs go on tmle `claude/x151-f18-pr`; the run branch stays at `0d99f070`.
- **Next:** register the step 7 record, open the library PR from `claude/x151-f18-pr`, then send
  the merge commit and the reruns-pending list to the release and re-run threads.

### 2026-12-22 02:15Z (settled records from the TRACKER drift check)

- **The rerun-9 run of `few_cluster_floor_tmle` is superseded; do not resume it.** Its HANDOFF.md
  (plans `claude/x151-regen-few_cluster_floor_tmle-r9-ck`, 12-14) stopped at RUN `7b31d2e0`. The
  study was then regenerated in full at `08a5e5ac`, a descendant of that RUN, and the record is on
  tmle main (`8b1ce291`, 12-18; its `manifest.json` names `08a5e5ac`). Any later re-run belongs to
  the consolidated one (`fixes/regen/screen/plan.md`), at a new commit, so the old checkpoints
  cannot serve it.
- **X151-F12 is fixed by cleverly-tmle #1102** (merged 12-09, `7bdd28ea`): a two-phase fit with
  non-constant user weights matches no support row and reads experimental. It is a label change,
  and no study moved.
- **`claude/x151-f1-regen-few-cluster-adaptive-learners` can be deleted.** It holds partial
  checkpoints of the stopped G11 run and its SUPERSEDED.md. Before this note, no Markdown, Python,
  CSV, JSON, text or log file on plans main named it.

### 2026-12-21 19:45Z (handoff note)

- **Step 6 done.** The ATT input read (two Claude Cloud shards, `claude/x151-f18-att-read-0`/`-1`,
  1.75 core-h, no errors) found no shortfall under declaration 5.1's filed rule: rule 1′ rejects
  no band, `L0.01_noid` `[F_att, 2F_att)` 756/791 = 0.956 (fresh alone 0.964), rule 3′ (a) ATT
  law share 0.9943. Refiled on tmle `claude/x151-f5-v0212` @ `0d99f070` (`PENDING` empty). ATT
  rule 1′ 0.914 predictive / 0.990 plug-in (dev + held + fresh 0.948); rule 3′ (a) ATT 0.9999.
  Family 0.525 predictive / 0.982 plug-in (0.575 without the ATT gates). Design review 2's
  minors n-1 to n-4 are in (`fixes/F18/step6/declaration.md` revision 3, `out/card_figures.txt`,
  `guide/studies.md`).
- **Waiting on Eric's go/no-go card** (declaration section 7.5: the read, both family forms,
  `scale_rigidQ` by block, departures D-7 to D-12, a counted null or not, cost).
- **Then step 7 on GCP** through a Remote Control session on Eric's laptop:
  `fixes/F18/step6/gcp-runner-brief.md` (RUN `0d99f070`, 4 Spot VMs, `--shard i/4` per block,
  28 VM-hours reserved, about USD 3, about 4.5-7 h). The record-pins test stays red until the
  step 7 record lands.

### 2026-12-21 18:30Z (handoff note)

- Step 5c ran (93 core-h; outputs `claude/x151-f5-v0212-out-0/1`). Rule v2 returned to review;
  diagnosis + review (`fixes/F5/v0212/diagnosis-5c.md`, `diagnosis-review-1.md`): bar artefacts.
  Eric 12-21 16:06Z chose "Corrected rule on the same draws" and "Report [A3_ATT] with its 3%
  shortfall". Rule v3 (`results-v3.md`, six declared departures D-1..D-6) selects: no clustered
  term (kappa 0), weighted df-cap scope, b 0, F 20, F_att 24, F_is 160, k_min 20.
- Step 5e on tmle `claude/x151-f5-v0212` @ 96d25cc5 (targeted tests pass except the record-pins
  test, expected until step 7).
- Next: fresh pilots (`pilots-brief.md`, two Sonnet runners, ~7 core-h), then step 6 declaration
  (replace the A0 mutation control, which cannot fire at kappa 0; size by the predictive form;
  A3_ATT reported) + Opus design review, then step 7 on GCP.

### 2026-12-20 07:00Z (handoff note)

- Eric 12-20 16:32Z raised block C's cap to 76 (card); brief is final, two runners requested.
- Eric 12-20 03:33Z answered all six step-5 cards (O-1 full size ~113 core-h; O-2 owned
  exception; O-3 gate scale_IS only at F_is 20; O-4 gate scale_rigidQ up to 6,000; O-5 b = 0;
  O-6 label LTMLE/IPSI sparse arms).
- Step 5a/5b done: library `claude/x151-f5-v0212` (RUN 04197336 for the run; head 0492aac8 adds
  NM1 contrast keys and learned-rule test fixes), harness `fixes/F5/v0212/d2_select.py`, brief
  `runner-brief.md` (D2_REV 36a770df). Implementation reviews 1 and 2: ready to run.
- Smoke projects block C at 74 core-h over its 70 cap (step total ~105 < 130). Card to Eric: raise
  C's cap to ~76 (recommended) or drop share/crd laws. Brief is DRAFT until he answers; then
  remove the DRAFT box (and if he descopes, change CAPS and re-pin D2_REV) and ask the
  coordinator for two Sonnet medium runners (shards 0/1).

### 2026-12-20 01:30Z (handoff note)

- **Step 5 plan** (F5's 0.2.12 multiplier re-selection on the calibrated SE):
  `fixes/F5/v0212/plan.md` rev 2, answering review 1 (`plan-review-1.md`: 2 blockers, 6 majors,
  all adopted or answered). Route: re-select b, F, F_is, F_att on the calibrated SE; derived
  counts C2/C3; reference-aware clustered term K1; candidates must forecast >= 0.90 per gated
  reading under the registered (99% lower end) reading, which settles D-F18-2 review M5.
- Cards O-1 (run step 5c, about 70 core-h), O-2 (few-cluster J <= 6 fallback), O-3 (scale_IS
  gating), O-4 (scale_rigidQ gating) are with Eric. Confirming review of rev 2 next.
- Latent bug I11: `median_bands` (multiplier.py ~1693) divides the multiplier out; unreachable
  today, fixed in the 0.2.12 PR before I10 makes it live.

### 2026-12-20 00:40Z (handoff note)

- **Step 4 (D-F18-2) done.** Eric 12-19 23:50Z chose "Read each bar with its SE". Both runners
  finished clean (outputs `claude/x151-f18-d1-out-0` @ `b49b1822`, `-out-1` @ `bb684010`). The
  dev selection chose **k_min = 20**: every candidate (1, 5, 10, 20) passed all 35 common bar
  readings, and 20 gave the narrowest intervals. Scale cells move from raw ~0.92 coverage to
  ~0.96 (SE/SD ~1.02-1.05). D7 at 20 does not fire (lowest witness ATT6_0.9_noid att 0.938, a
  filed F15 family). Results and provenance: `rows/X151/fixes/F18/d1/results.md` (+ json).
- Library: `PROPENSITY_CALIBRATION_MIN_TREATED = 20` with the provisional inference.md sentence,
  on `claude/x151-f18-calibrated-g` (targeted tests rerun at 20).
- **Next:** step 5 (F5 multiplier joint re-read on the dev draws); settle review M5 before step
  6; Q4/Q5 need the laptop.

### 2026-12-19 22:15Z (handoff note)

- **Step 3 done** on cleverly-tmle `claude/x151-f18-calibrated-g` @ `26f467c0` (pushed; the PR
  opens with the step-7 registered run). The Opus implementation review found no blocker; its
  fixes are in: each stratum calibrates on its own rows and the marginal curve aligns within
  strata (mixture identity kept); arm counts read the mechanism each group's curve stored
  (DR-TMLE reads its targeted one; missing-outcome DR-TMLE stays raw); DR-TMLE ranks by the
  fitted mechanism; `raw_propensity_variance` only where calibration would apply; doc fixes;
  witnesses (weighted zero-weight rows, three-arm ATT/ATC from `pair_odds`, stratified balance,
  DR-TMLE counts). Exact-law and golden checks that read the fitted mechanism are pinned to it.
  All touched modules pass locally; `nox -s docs` and docs_impact run at PR time.
- **Step 4 (D-F18-2):** script and brief on plans `claude/x151-f18-d1` @ `e25303a1` (script
  `b6d96c59`), Opus design-reviewed and fixed; the `raw` variant reproduces main bit for bit.
  Two Sonnet runners requested (shards 0 and 1, outputs on `claude/x151-f18-d1-out-<shard>`).
  Read with `select` (dev only), then `d7 <k>` and `forecast <k>` over both shard roots.
- **Open with Eric:** card on how the per-cell bars read noise at R = 600 (recommended: with
  their SE, plus a no-pass fallback; the script's `BAR_FORM = "se"`). The review's M5 (which
  reading the step-6/7 gates use) must be settled before step 6.
- **Next:** read the runners' output under Eric's bar choice, then step 5 (F5 joint). Q4/Q5
  still need the laptop.

### 2026-12-19 23:10Z (handoff note)

- **Step 3 nearly done** on cleverly-tmle `claude/x151-f18-calibrated-g` (pushed, no PR yet: the
  PR opens with the step-7 registered run). Beyond the 19:35Z list it now has:
  - the calibrated curve is shifted, by a constant times each row's weight, to the mean of the
    curve at the fitted mechanism (fold by fold on fold targeting), so CV-TMLE fold means
    survive and zero-weight rows (two-phase) stay zero;
  - `Fluctuation.variance_mechanism` stores the calibrated propensity; the missingness tilt reads
    it (its gamma = 0 reproduces the report); the truncation sweep recalibrates through retarget;
  - `Inference(calibrate_propensity=)` with SHORTCUTS, longitudinal refusal of False, Riesz
    unread-settings, CTMLE options table; settings page row; inference.md section "Calibrated
    variance propensity"; invariant under "Weights, bounds, and sensitivity";
  - support qualifier `raw_propensity_variance` when a TMLE/DRTMLE fit sets False;
  - conftest fixture `without_propensity_calibration`; parity tests (CTMLE, Riesz, regimes,
    composite, registry) and hand-rebuild witnesses pinned to the fitted mechanism. The DRTMLE
    hand rebuild now reproduces the reported curve from the stored calibrated mechanism.
- **Review notes for the implementation review:** marginal sensitivity bounds (an AIPW
  estimator) keep the fitted propensity (D5 limit); stratum estimates calibrate across strata,
  not within; on small fixtures the calibrated arm count can fall far (oracle g, 60 clusters:
  label count 172 to 47), which D-F18-2 and F5's selection must read.
- **Next:** finish the affected-test sweep, docs checks, Opus implementation review, then the
  D-F18-2 brief (step 4). Q4/Q5 still need the laptop.

### 2026-12-19 19:35Z (handoff note)

- **D1 and D2 answered** (Eric 19:19Z): R1s, on by default for TMLE and DRTMLE.
- **Plan rev 5 as reviewed** (R1s, P04c with a10) lands in this PR. #1726 had merged at its
  earlier R1v state; the R1s commits were not pushed then.
- **Step 3 started:** library branch `claude/x151-f18-calibrated-g` (cleverly-tmle, from main
  fce36a9b). New module `estimators/_propensity_calibration.py` (constrained PAVA with the k_min
  merge, R1s variance propensity, binary ATT/ATC matrices, D9 pair calibration), a variance
  submodel passed to the influence curve only, `arm_counts` on the variance propensity, keyword
  `calibrate_propensity=True`, D4 column, unit tests U1-U11.
- **Next:** finish step 3, Opus implementation review, then the D-F18-2 brief (step 4). Q4/Q5
  still need the laptop.

### 2026-12-19 12:55Z (handoff note)

- **P04 done** (all 9 arms, plans `fixes/F18/probes/p04_out/`), plus P04b (misspecified-Q arm a9)
  and P04c (replay-only R1s vs R1v, 6 arms x 600 and a10 x 40), run in this thread. Plan rev 5
  merged (plans #1726, three Opus review rounds): the estimator self-normalizes in R, so the
  remedy moved from R1 to **R1s** (variance weights: calibrated level per level set, shape of the
  auto-bounded ĝ; estimate unchanged).
- **Cards waiting on Eric:** D1 re-asked (R1s / R1v / R1, recommend R1s), D2 (default on). The
  earlier R1v D1 card was withdrawn.
- **Next:** on the answers, write the D-F18-2 brief (step 4; candidates k_min 1/5/10/20, rule in
  plan step 4) and start step 3 (library branch `claude/x151-f18-calibrated-g`). Q4/Q5 still need
  the laptop.

### 2026-12-19 08:35Z (handoff note)

- **F18 cards all answered** (Eric 06:40Z, every recommended option; D2 re-asked after P04).
- **D11 merged:** cleverly-tmle #1225 (main 14825619) states F18's measured limit and cause in
  `docs/technical-reference/inference.md`.
- **P04 running** in thread "Run X151 F18 P04 probe" on `fixes/F18/p04-runner-brief.md`
  (RUN 5126151d, PROBES_REV 220ffca8 after plans #1722 switched `penalty=None` to `C=np.inf` for
  sklearn 1.10). Arms a8 and a1 finished before the switch and are kept; output goes to plans
  branch `claude/x151-f18-p04`. About 3 h left.
- **Next:** read `p04_summary.py` output; send the step-2 card (D2 with P7, P8 and the
  regeneration list), then D-F18-2 per plan rev 4. Q4/Q5 still need the laptop.

### 2026-12-19 01:40Z (handoff note)

- **LAP registered and merged:** cleverly-tmle #1224 (main 5126151d). One runner finished in about
  6.5 h. Gated rules stay green; P-ok's sanity row on L1 reads over-wide (coverage 0.987, SE ratio
  1.155, 99% interval to 1.231 above the 1.20 screen) and joins X151-F5's claims in `red_cells.py`.
- **All post-release cloud reruns are registered** (Q1, Q2, Q3, IW, LAP). Q4/Q5 need the laptop.
- **F18:** ten cards (D1, D3-D11) still with Eric; write the P04 runner brief once answered.

### 2026-12-18 21:00Z (handoff note)

- **Merged today:** cleverly-tmle #1208 (Q3), #1215 (clustered in-sample), #1217 (Q2 few-cluster
  floors, shipped floors kept under X151-F5), #1221 (IW record fe589404, 19/19 gated pass; main
  bb849fd1) and #1220 (three C-TMLE records; main b15c782d). #1220 admits the parametric
  `kappa_cubic__ate__corrected` over-wide red as an `ACCEPTED_BY_EXCEPTION` entry owned by X151-F5
  (Eric's card, 2026-12-18 15:04Z), with a C11.binary measured limit, and re-searched that
  subject's clause witnesses (coverage now `shift/0.7`, in-band SE ratio `none`).
- **IW** finished in minutes, not 15-17 h: its `L1_large` keys fit no model. Results checked as
  genuine (sampled checkpoints recomputed locally, 0 failures).
- **LAP** runner (LAP-1) is running from zero on `rows/X151/fixes/regen/post-lap-brief.md`
  (about 52 h; earlier checkpoints never pushed). When it reports "LAP relay needed", the
  coordinator starts LAP-2 on the same brief. Register its record when it reports.
- **F18:** ten cards (D1, D3-D11) still with Eric; P04 runner brief once answered.
- **Q4/Q5** need the laptop.

### 2026-12-18 07:30Z (handoff note)

- **Q3 merged:** cleverly-tmle #1208 (main 7080b8f6). Package floors kept as registered
  (`point-floors-registered.csv`); the record's raised table is `point-floors.csv`, owned by X151-F5.
- **Q1 clustered in-sample:** PR #1215 open (branch `claude/x151-post-clustered_in_sample_tmle`),
  Opus implementation review done and fixed; merge on green.
- **Q1 C-TMLE (three studies):** branch `claude/x151-post-ctmle_oat_per_arm_parametric_crossfit`
  (cc438021, built on the #1215 branch), reviewed and fixed. The gated parametric study has one
  over-wide red (`kappa_cubic__ate__corrected`, SE ratio 1.068, CI to 1.082). It needs an
  `ACCEPTED_BY_EXCEPTION` entry (owner X151-F5) once Eric answers card
  cmsg_013CscbJrJhves7imeu355zqEgDZxwne3v3kPnJ3J85pNf; then open its PR after #1215 merges.
- **IW / LAP:** waiting on Eric's card cmsg_013CscbJrJhves7imeu355zqR2ntUJsJH88FWoXTJWRrkM
  (run IW ~240 core-h in 4 shards, LAP ~200 core-h). Checkpoints on plans branches
  `claude/x151-post-inverse_weight_calibration` and `claude/x151-post-learner_assessment_point`.
- **F18:** plan rev 4 merged (plans #1694, `fixes/F18/plan.md`, three review rounds). Ten decision
  cards (D1, D3-D11) are with Eric; D2 (default on) is re-asked after P04. Next: P04 runner brief
  once the cards are answered.
- **Q2** runner still running; Q4/Q5 need the laptop.

### 2026-12-18 03:30Z (handoff note)

- **Q3 step 0 passed** (736 of 736 keys equal at 08a5e5ac; `fixes/regen/step0/result.md`).
- **Q3 registration** is on cleverly-tmle `claude/x151-post-few_cluster_point_estimands`
  (combine e6c2d14a, primary 09588d60, registration a7773d91). Opus implementation review
  running; then the records PR, CI and merge.
- **Q3 finding.** Positive reds fall (2,749 to 1,149), but the F5 leverage widening pushes
  positive SE-ratio ends past the clause-2 ceiling of 1.20. The record's floor rule therefore
  raises 62 keys (up to 30-40 clusters) on IID-control reds alone, with no positive red at or
  above a package entry. The primary ATT over-covers (0.981, SE ratio 1.78). Under Eric's 12-13
  15:53Z over-width ownership, the package floors are kept; the package-table test is a strict
  xfail owned by X151-F5, pinned by `test_every_raise_over_the_package_tables_is_over_width`.
  The 0.2.12 F5 study must re-declare these floors.
- **Q1:** the IW record needs about 60 h on 4 cores (109,500 property keys), not 1 core-h. The
  runner was told to stop IW (keep checkpoints) and run the other Q1 rows. IW needs a sharded
  plan (`--shard i/4`, then `--merge`) and a budget go. **Q2** runner is running.
- **Next:** Q3 PR, Q1/Q2 records PRs as their runners report, IW plan, F18 fix plan.

### 2026-12-17 20:30Z (handoff note)

- **Merged:** cleverly-tmle #1200 (D13/T13 supported with limits; Eric's card 17:34Z) and #1202
  (ATT_ARM_FLOOR 24 plus the record `tests/canonical/sparse_arm_support/`, main 08a5e5ac).
- **sparse-arm-support:** ran at c3eaa04e (172,400 replicates, 0 errors). Registered verdict:
  fail, on the wrong_arm control only. Amended pass accepted by Eric at 17:42Z. Deviation record
  in `fixes/F5/registered/diagnosis/`. The units stay on plans branch `claude/x151-sas-run`
  (keep it).
- **New finding X151-F18** (major, `findings/X151-F18.md`): scale cells at n = 8,000 under-cover
  (0.91-0.92). Probes p01 to p03 (`fixes/F18/`) show the IC SE is short when the propensity model
  carries noise covariates in a fixed-count sparse region. The SD is unaffected, and a known or
  correctly specified g restores SE/SD to 1.0. **Next:** an F18 fix plan (Opus), then review.
- **Post-release reruns:** RUN pinned at 08a5e5ac (`fixes/regen/post-release.md`). The
  coordinator was asked for 2 runners, Q1 and Q2, which report to this thread. Q3 step 0 needs an
  Opus design review. Q4 and Q5 need the laptop (or a VM for Q4).
- Other open follow-ups for 0.2.12 are in the older notes below (X54 xfails, seed roots, MSM
  multiplier and the others).

### 2026-12-16 22:5x: Eric resumed all of X151 (card "Resume all of X151 now")

- Three decision cards posted in the thread: ATT claim scope (rec E1, floor 24, 8 cells), family
  bar (rec: run with the ~0.89 forecast stated, 2x R on rule 3' cells), F15-F17 acceptance (rec:
  accept, add the k=6 and steep-tail families).
- The floor-24 and re-pin patches apply cleanly to main 7deec9b9: cleverly-tmle branch
  `claude/x151-f5-floor24` (6c811966 floor 24, 779c639e re-pin); `test_arm_leverage.py` passes.
  No PR yet: the re-pin waits on the cards and the review-1 remediation.
- Eric 23:07Z: F15-F17 accepted, families added (card). Findings filed as
  `findings/X151-F15.md` to `X151-F17.md`.
- Eric 23:07Z also chose E1 (floor 24, 8 clean ATT cells) and "run, state the ~0.89 forecast"
  (FAMILY_BAR 0.95, rule 3' cells at 2x R). Remediation on tmle `claude/x151-f5-floor24`
  9b25b9a3: ATT_POOL = 8 cells, ATT_FILED (4, reported at D7's R), ATT_POOL_D7 (12, reported),
  ATT rule 1' gate, family 0.888 stated, 172,400 replicates, core 8.0 core-h. Opus confirming
  review running (writes `fixes/F5/registered/repin/review-2.md`). D13/T13 label assessment by
  an Opus reviewer running (writes `d13-t13-review.md`).
- Sequencing: `ATT_ARM_FLOOR` moves the ATT/ATC labels every post-release record carries, so the
  twelve reruns pin `RUN` only after the floor is final (floor-24 commit merged, or floor 40
  chosen). Otherwise they would run twice.

### 2026-12-16 resumed (thread "Audit positivity, truncation and balance (X177)")

- No record of the twelve has usable output (see `fixes/regen/post-release.md`): every run was at
  a pre-release `RUN` and none finished. Each reruns at post-release main. The brief groups them
  Q1 to Q5, at about 1,580 core-h, or about 813 if the step 0 replay for the property shards passes.
- Q4 (L-A1) and Q5 (L-D3R, L-A2R) need the laptop (R Docker references, CRAN blocked in the
  cloud) or a GCE VM for L-A1. The laptop is offline.
- Coordinator 12-16 15:13Z: briefs only, no runners until Eric answers on the large runs and on
  resuming the parked 0.2.12 F5 work (D13/T13 included; paused by Eric 12-10, two cards and
  F15-F17 acceptance still open).
- Next: on Eric's go, set `RUN`, request Q1 and Q2 runners, and get the step 0 design review.

### 2026-12-14 coordinator handoff

0.2.11 is published. [Release evidence](https://github.com/esbraun/cleverly-beta-plans/blob/1fe29fbf0391b7fa0ad816261fea7d0d4d4c7b5b/rows/RELEASE-0.2.11/progress.md#completed-on-2026-12-14)
records #1154, the verified merge SHA, all 41 successful main jobs, both package
indexes, the clean Python 3.12 pandas installation and Pages deployment.
The merge freeze is lifted. Earlier instructions to merge, tag or publish are complete.

**X151 stays open.** The [12 pending records](https://github.com/esbraun/cleverly-tmle/blob/v0.2.11/tests/canonical/reruns-pending.md)
retain their earlier evidence. The [runner mapping](https://github.com/esbraun/cleverly-beta-plans/blob/1fe29fbf0391b7fa0ad816261fea7d0d4d4c7b5b/rows/RELEASE-0.2.11/plan.md#twelve-pending-records)
lists the studies by work item. Register each replacement in its own records PR
against post-release main and remove its manifest pin and disclosures together.
Publication did not restart the paused queue.

**Separate 0.2.12 work.** X151-F5 owns the validation study and width findings,
including the MSM and multiplier checks below. Reassess D13 and T13 support
separately. Both remain experimental pending that review.

## Earlier release snapshots

### 2026-12-14 20:20 UTC release checks

[Release handoff](https://github.com/esbraun/cleverly-beta-plans/blob/1fe29fbf0391b7fa0ad816261fea7d0d4d4c7b5b/rows/RELEASE-0.2.11/progress.md) records the implementation review,
28 verified notebooks and 73 matching interval screen rows. #1154 at `139d7b36d9`
now guarantees band eligibility for both unseeded replay tests. CI and verification
are running. Docs-impact passed. The coordinating Codex session on eudaimonia owns
the merge commit and publication after green main under Eric's direct authorization.
This supersedes the earlier squash and queue instructions. X151 retains the twelve
deferred registrations and the 0.2.12 F5 and D13/T13 follow-up.

### 2026-12-14 16:48 UTC replacement PR head

GitHub now shows #1154 at `7cee077138cee31e330b035ecd6018a6449b3765`.
[CI](https://github.com/esbraun/cleverly-tmle/actions/runs/49339378346) and
[verification](https://github.com/esbraun/cleverly-tmle/actions/runs/49339378345)
started. Docs-impact run 49339378429 was followed by 49339442616. Check the
latest required runs for this head before merging. The old PR failures below
belong to the earlier head. Main still fails G7. The twelve pinned records
supersede #1152's claim that every affected study was regenerated.

### 2026-12-14 16:45 UTC release gate correction

[Release audit](https://github.com/esbraun/cleverly-beta-plans/blob/1fe29fbf0391b7fa0ad816261fea7d0d4d4c7b5b/rows/RELEASE-0.2.11/plan.md#2-gate-status). Main `608d54be0a` is red.
[Run 49197866213](https://github.com/esbraun/cleverly-tmle/actions/runs/49197866213)
had 33 failed jobs. The earlier green-main statement below was wrong. #1154 still
pointed to `1bf82eec35` with failed CI and verification. The integration branch
`codex/x151-release` reached `62211848e5`. Check live refs and local logs before resuming.

Eric's December 13 23:06 UTC instruction permits release with the twelve records
listed in the [post-release table](https://github.com/esbraun/cleverly-beta-plans/blob/1fe29fbf0391b7fa0ad816261fea7d0d4d4c7b5b/rows/RELEASE-0.2.11/plan.md#twelve-pending-records).
The integration branch pins them at `8df9d039a6` and discloses the earlier evidence
in support limits and docs. The adaptive IPTW comparison needs a replacement even
though the first regeneration landed. X151 retains F5 and D13/T13 review for 0.2.12.

Next finish review, push the fixes to #1154, check every job on its final head and
follow the [release plan](https://github.com/esbraun/cleverly-beta-plans/blob/1fe29fbf0391b7fa0ad816261fea7d0d4d4c7b5b/rows/RELEASE-0.2.11/plan.md#6-steps) for merge and publication.
The merge-commit instruction there takes precedence over the old squash note below.
No tag until the exact merged main commit passes. No new studies started by the gate audit.

### 2026-12-14 16:29 UTC release remediation

The integration branch `codex/x151-release` starts from #1154 at `1bf82eec35`.
Through `204a3cf8b0` it contains the two slow sensitivity tutorial fixes, repeated
omitted-variable variance correction, weighted and few-cluster checks, derivative
pilot replay, sampled-refuter verdict scope and sizing, RM18 readings, interval
comparisons and D13. The S1 row passes but the SE ratio is 0.9106. Retain D13's
experimental status for reassessment in 0.2.12. X130 withholds the subset verdict
on point fits. Its p-value still determines the registered rejection count.

Local worktree `~/x151-release`. In progress are TWINS execution, the interval
screen, clause witness searches and targeted design and registry tests. Logs sit
beside the worktree under `x151-*.log`. Check live processes before resuming.
Next review the remaining changes, push the integration commits to #1154 and
verify every required CI job. No publication or tag yet. The release authorization
and deferred work below still apply.

## Earlier handoff

## RELEASE PR STATE 2026-12-14 ~07:15Z (usage ends 07:45Z; all work stops)

- Release PR: cleverly-tmle #1154, branch `claude/project-thread-rnoq4v` (head 1bf82eec35) (version 0.2.11, release
  notes, tutorial re-exec; plots tutorial on weak_overlap 0.5 per Eric 02:27Z). Main was green at
  608d54be after #1152 + #1153. #1154 is NOT merged: its CI was red on ~126 tests, all from the
  regenerated X151 records meeting stale quotes, readers or notebooks (none is a library bug except
  the OV fix below). Eric has given full PyPI permission (msg cmsg_01SGEzGjUnRawkmyRzYxJfL9GSksu65ouMdFVSj6Kw7znm).
- Fixed and pushed on #1154 (this session): F5/F1 test fixtures; omitted-variable `_clamped_limit`
  now takes the leverage multiplier (src fix); validation-grid headlines/counts with owners;
  index.md matrix (case-control + stacked arm-indexed now `reporting`); failure-bound threshold
  rows on 26 study pages; two manifests set to `reporting` (Eric card "Approve the manifest edit");
  stale provenance-revisions row removed; release notes no longer name an X145 range
  (roadmap_layout); plots + collaborative-tmle main paths trimmed under 2,000 words; composite
  high-arm quotes moved to the regenerated record (0.9263 / 0.8992, tolerance-exit 0.925);
  notebooks re-executed on 0.2.11 (see the commit list on the branch).
- slow-tests on head 1bf82eec35 (06:25Z): 2 failed, 22 passed. `test_tutorial_refits_at_documented_size`
  for collaborative-tmle (tests/unit/tutorial_semantics/collaborative_tmle.py:480, omitted-variable
  tipping/at-share limits quoted 1.2 / 0.48 / 0.025 / 0.0070) and survey-nonresponse
  (survey_nonresponse.py:508, E-value/robustness-value quotes). Likely cause: the OV `_clamped_limit`
  leverage fix moved the sensitivity limits. Fix: run each refit locally
  (`pytest -q tests/unit/test_documentation_runtime.py -k "collaborative or survey" -m slow`), print
  the new values, update the notebook prose + the semantics asserts to them (quotes only, no
  tolerance loosening), re-execute both notebooks.
- STILL RED on #1154 (fix approach for each; all are reading/quote/design updates, judge each, never
  lower a floor or reseed):
  1. `tests/unit/test_interval_audit.py` screen rows + `test_the_quoted_composite_numbers` and
     `test_the_quoted_stratified_drtmle_foldwise_numbers`: regenerated records now carry the shipped
     (logit/t) interval, so committed == shipped (composite 0.92625, foldwise committed 0.93975).
     Refresh `tests/canonical/interval-audit-screen.csv` with
     `python -m tests.studies.evidence.interval_audit --screen` (single-threaded: it did NOT finish in
     50 min in the cloud, run it locally or with no timeout) and rewrite the two
     quoted tests and the generated block of observational-missing-data-dr-tmle.md (lines 30-35) to say
     the regenerated record already records the shipped interval. Also `shipped_columns` tests for
     canonical-stratified-tmle, composite-missing-drtmle, stratified-drtmle-foldwise.
  2. asymmetric_audit screen for canonical-stratified-tmle:
     `python -m tests.studies.evidence.asymmetric_audit canonical-stratified-tmle --jobs 4`.
  3. weighted_tmle (`test_weighted_tmle_method_study.py`): cleverly `rr` SE is 1.0079 x the exact bound
     = the F5 multiplier; read the bound share with `estimate.leverage.multiplier` divided out (record
     must carry it, else refit one rep), and the paired `or` verdict moved equivalent -> superior:
     update the reading + page, owner X151-F5.
  4. drtmle_foldwise_fix6 results: small-stratum row now reads `clean`, not `defect suspect` (F1/F5
     regen fixed it): update the reading and the D13 experimental mark (Opus review: is the
     experimental label still needed).
  5. few_cluster_confirm: recomputed sandwich no longer equals the package SE (0.221 vs 0.311): the
     package SE now includes the F5 multiplier and F1 df; divide out the multiplier in the witness.
  6. refuter_sanity_sizing: refuter-sampled I2-F declared interval (0.95787, 1.08172) vs regenerated
     (0.95953, 1.08360); refuter_sampled_registry (3) same cause. Re-declare from the regenerated
     record (Opus review).
  7. rm18 one_sided_bias: committed readings rebuilt differ from committed artefacts (regen'd input).
  8. Design/registry readings that moved with the regen: adaptive_iptw frozen pilot,
     asymmetric_wald_design, band_cell_mapping t14, band_t_reference_design (2),
     clustered_in_sample_design (7), ctmle_derivative pilot rows (2), reassignment_pilot P-ins,
     sensitivity_limit_coverage_registry (2), paper property verdicts ctmle-oat-per-arm-parametric
     (+crossfit; these records are post-release S3R rows: keep the pre-regen record pinned instead).
  9. property_differential witness tests (22): not re-run this session; rerun them first.
  10. Notebooks: 11 of the 12 stale ones re-executed and pushed. `twins-causal-inference` FAILED to
      execute on 0.2.11 (cell error, not investigated): run
      `python scripts/execute_notebook.py docs/examples/twins-causal-inference.ipynb`, read the error
      (likely an F1/F5 SE or label change the tutorial asserts), fix the tutorial or its semantics file.
- After CI is green: merge #1154 (squash), tell the coordinator, then message the RC queue thread
  "Run the local Study queue" with Eric's permission message attached: it pushes tag v0.2.11, approves
  the PyPI environment, runs `gh release create`, and runs Pages. Then post-release records below.
- Known F5 gaps owned X151-F5 (0.2.12): MSM coefficients do not take the F5 multiplier;
  `multiplier.py` ~line 1693 may mix `_band_std_error` and `_critical_std_error` (check before 0.2.12).
- Thread "Resolve X151 audit blockers" stops here at the usage deadline; leave it open until #1154
  merges and v0.2.11 is on PyPI.

## HANDOFF 2026-12-14 (0.2.11 release; then all work stops, Eric 12-13 22:59Z)

- Code PR: cleverly-tmle #1152 (branch `claude/project-thread-rnoq4v`, head 78b2ba08d2): F1
  effective-cluster t reference, F5 experimental leverage correction (`ATT_ARM_FLOOR`=40),
  cross-fitted LTMLE floors contrast 5 / arm means 5, every collected regen record, red-cell
  owners, docs refresh, implementation-review fixes. Eric 12-13 23:06Z: release WITHOUT the
  in-flight rows; register them afterwards as post-release items.
- Post-release (in flight or not run at release; each lands as its own records PR, re-pinned
  to the post-release main): cloud C2R, P5R, P8R, the 4 S3R rows (learner_assessment_point and
  the 3 `ctmle_oat_per_arm_parametric*`); local L-D3R (rerun-10), L-A2R (rerun-3), L-A1
  (local queue paused, plans #1602); the IW/T12 reruns. Until each lands, its page keeps the
  pre-regen record with a `tests/canonical/reruns-pending.md` row.
- 0.2.12 F5 follow-ups (owner X151-F5):
  - The registered F5 study: few-cluster over-width (kappa from D6 on ~100-cluster laws double
    counts F1's t at small K_eff), unclustered over-width on known heavy weights
    (case_control_known_prevalence j2, learner-assessment-reassignment L1/ate),
    stacked-mar-arm-indexed-cvtmle 2 cells.
  - The 6 X54 strict xfails in the few-cluster design tests (each reason names its moved value):
    re-declare against the regenerated records.
  - Shared seed roots: `test_study_seed_roots` RunPins for the regen's same-seed reruns; decide
    SHARED_ROOTS or reseed.
  - `replicate.py` `_plugin_variance` minor from the implementation review.
  - `_support_rows.py` ~2927 still prints the old ctmle-derivative numbers (coverage 0.9263):
    re-read the support row, then drop the 3 empty red-cell keys (ctmle-derivative-coverage-draws,
    strata-boundary-mean, F4-calibration-draws).
  - canonical-stratified-drtmle paired ate[V=2] efficiency/calibration red: compare with the prior
    record; stale MEASURED_LIMITS in the few-cluster design.
  - Findings F15 (ATT near floor), F16 (steep tails), F17 (L0.01) await Eric's acceptance.
- Paused 0.2.12 work (unchanged, see PAUSED below): D7 floor 24 + registered re-pin patches in
  `fixes/F5/registered/repin/`, re-pin review-1 remediation, its two open cards.
- Resume only when Eric starts 0.2.12 work.


- STOPGAP CHOSEN 2026-12-10 (Eric: "Ship F5 as experimental stopgap"): 0.2.11 ships the arm
  leverage correction as provisional. Below its floors the label is experimental
  (`sparse_arm_plugin`). The registered validation (X151-F5; F15-F17) follows in 0.2.12.
  - Docs: cleverly-tmle e6dc31285f. `technical-reference/inference.md`, roadmap F44 and the new
    user-guide section "Treatment groups with few effective rows" say the constants (b=0, F=20,
    F_is=160, kappa, `ATT_ARM_FLOOR`=40) came from exploratory development runs (D5/D6), not
    registered validation. They also say no interval near a floor carries a validated claim.
    No code or registry entry claimed validation: `_inference_status.py` already says provisional.
  - Release note for the 0.2.11 release PR (release notes are written there): "The arm leverage
    correction for sparse treatment groups ships provisional: estimates below its floors are
    labelled experimental, and its registered validation (X151-F5) follows in 0.2.12."
  - `docs_impact --worktree` still lists branch-wide pages from F1+F5 (notebooks,
    `reading-output.md`, waivers such as `api/plotting.md`, `collaborative-tmle.md`). Fix or waive
    them in the row PR.
  - Joint F1+F5 regeneration brief: `fixes/regen/runner-brief.md` and `inventory.md`, design
    review and confirming review fixed (plans 131d5a8f, 3b952a27). 85 directories + property +
    `few-cluster-confirm`, about 2,081 core-h: 21 cloud runners (P0-P11, A3, C1-C4, S1-S3, F;
    1,372 core-h) and a local queue L-A2, L-D1, L-D2, L-D3, L-D4, then L-A1 (709 core-h, about
    46 h). It supersedes F1 Part 2 and `fixes/F1/property-brief.md`. `RUN`=9029c60edc (tmle head;
    re-pin after any tmle commit). Ready to launch once the coordinator assigns runners.
  - Ctmle per-arm status RESOLVED (cleverly-tmle be3d6cce): the `ctmle_oat_per_arm_parametric*`
    studies admit `sparse_arm_plugin`, record a per-row flag, and report the labelled count and
    coverage per cell beside the supported coverage. The gates still read every shown interval:
    excluding labelled fits would empty cells and void the unit sizing and accounting, and the
    unconditional gate is stricter. Thresholds and seeds are unchanged.
  - Open before launch: a Docker-capable runner for 15 directories (about 333 core-h); the OVB
    replay; final constants (a D7 or registered-study change moves every row again).
  - Open for release sequencing: if 0.2.11 ships before the regeneration, every moved record
    needs a `tests/canonical/reruns-pending.md` row and its page notes. Otherwise 0.2.11 waits
    for the regeneration.
- PAUSED 2026-12-10 21:00Z (Eric: "save usage by stopping work not needed to support the next
  pypi release"). All 0.2.12 prep is stopped; only the 0.2.11 joint regeneration continues.
  - D7 DONE: valid, selected F_att=24 (`fixes/F5/d7/result/result.md`). Not used by 0.2.11: the
    tmle branch `claude/project-thread-rnoq4v` stays at `ATT_ARM_FLOOR`=40 (regen records carry
    labels at 40).
  - Floor-24 tmle commit and the registered sparse-arm re-pin exist only as patches:
    `fixes/F5/registered/repin/0001-*.patch` (floor 24) and `0002-*.patch` (re-pin). Apply them
    on a fresh tmle branch from the 0.2.11 head after 0.2.11 merges. The local branch
    `claude/project-thread-rnoq4v-d7` was never pushed (blocked); the card asking for it is moot
    once 0.2.11 merges.
  - Re-pin design review 1 (`registered/repin/review-1.md`) is NOT yet remediated: B2 (the 12-cell
    pool passes 0.62), M1-M5, m1-m6. Two Eric cards are open: ATT claim scope (rec: 8 cells, k=6
    mixture and steep-tail mirror filed red under X151) and family bar (rec: run with the ~0.89
    forecast stated, 2x R on rule 3' cells). Next on resume: apply the chosen options and the
    review fixes, get a confirming Opus review, set `RUN` in `registered/runner-brief.md` (blank
    now; its counts still say 140,000 replicates / 6.5 core-h, the re-pin's are 164,400 /
    7.6 core-h core + 63.3 core-h sl), then request runners.
  - Findings F15-F17 still await Eric's acceptance (add the k=6 and steep-tail families).
- F5 D7 PINNED 2026-12-10 (`fixes/F5/d7/`, plan rev 5.5): plans content 3b952a27, `RUN` set in
  the next brief-only commit; library 17bbd63c2b (src-identical to tmle 9029c60e). An ATT/ATC
  label floor selected monotonically from {20, 24, 28, 32, 40} on stream `x151-f5-d7`. 16 cells
  (12 gated, 4 reported), 49,600 fits, 2.9 CPU-h, 2 cloud shards of 62 units. Pooled null 0.945
  (Eric, 12-10 17:53Z; Holm 0.01, per-cell 0.935, CP99 >= 0.92); `--pool-null` refuses other
  values outside `--smoke`; the precheck's 0.95 block is a labelled sensitivity. Invalid if the raw
  control passes, an in-sample flag fires (about a 1.8% chance under the plausible truth) or
  errors exceed 0.005. Precheck at `BASE_R` 2400: plausible truth F=28; predictive P(pass) at
  20/24/28/32/40 is .26/.41/.70/.85/.80, rule 6' .21.
- Branches: plans `claude/project-thread-04a0pn` (PR #1404 open), `claude/project-thread-04a0pn-x146-note` (#1410).
- Running jobs: none in the background besides reviews. Scratch: /tmp/audit-X151, /tmp/claude-0/x151-s1,
  /tmp/claude-0/x151-f1-plan, /tmp/claude-0/x151-f2.
- Pinned cleverly-tmle commit: 7fec4e78. Venv: `uv venv --python 3.13 && uv pip install -e ".[dev]" catboost psutil`.

## Log

One dated entry per step, newest last.

- 2026-12-06: row opened (roster approved by Eric).
- 2026-12-06: thread started; S1 declared (alarm X150-F5); X150-F2 reproduced (dominant weight).
- 2026-12-06: S1 design reviews 1 and 2 (run as is); S1 run, blocker confirmed: X151-F1.
- 2026-12-06: X151-F2 fixed (structural check per replicate type), impl review approve with fixes,
  remediated, re-review approve; PR #1012 opened.
- 2026-12-06: F1 plan rev 2 (Opus high), review 2 approve with fixes; rev 3 written.
- 2026-12-06: fuzzer on point-cluster, point-weights, point-case-control; p10, p11; ladders done;
  tutorials re-executed.
- 2026-12-07: D2 shards 1 and 2 ran and merged.
- 2026-12-07: coverage.md written (C1 to C7, T1; probe outputs rerun at 7fec4e78 in probes/out, p12
  to p15 added, support cross-check run on the fuzz output); minors filed as X151-F7 to F10, the
  text case-control outcome added to X147-F6.
- 2026-12-09: decision cards (a), (b), (c) posted to Eric.
- 2026-12-09: Eric answered (a) i, (b) lead, (c) both; D2 selection run, `lead` selected.
- 2026-12-09: plan rev 6 written; review 4 + re-review remediated; confirmation clean.
- 2026-12-09: F5/F4 plan written (fixes/F5/plan.md): arm-Kish label floor, D3 then registered
  study; probes and outputs in fixes/F5/probes/ (about 4.5 CPU-hours).
- 2026-12-09: F5 plan rev 2 (review 1 remediated); R6 run: unclustered mix6 ATT 0.829 at R = 2000,
  drafted as X151-F14; rev 2 probes in fixes/F5/probes/ (about 0.3 CPU-hours, `cd198b3d`).
- 2026-12-09: F5 plan rev 3 (re-review items 1-11 remediated): Holm failure tests plus a pooled
  boundary bar, fixed routed set, safety gate on the not-`supported` share, registered rows at
  R >= 2000, SuperLearner detector block; probes `oc_floor.py` (no fits) and `lab_w3.py`
  (cleverly-tmle `f0ae0abd`, 7 CPU-seconds). D3 about 28 / 67 CPU-hours, registered about 20 core
  / 135 with both optional blocks.
- 2026-12-09: F5 plan rev 4 (confirmation items 1-6 remediated): boundary rows at 8000 supported
  replicates with an honest fallback; higher D3 rungs (43 cells) so calibration has readings at
  every regular candidate; control 4 re-tuned (w/g 0.59F, power 0.995 at 0.92); bootstrap-SE
  SE-ratio test (false fail 0.003-0.011 under t(5), against up to 0.32 for the fixed spread);
  F = 300 unresolved, rule 6 = return to review; detector on supported replicates. Probes
  `oc_floor2.py`, `se_sd_check.py`, `b2_holm.py` (no fits). D3 about 31 / 70 CPU-hours,
  registered about 24 core / 29 with fallback / 144 with both optional blocks.
- 2026-12-09: F5 D3 declaration, runner brief, code and tests (`fixes/F5/d3/`, run commit `9c733212`;
  15 tests pass); smoke at cleverly-tmle `a8e33bfe` (all cells, 0 errors; selection runs end to
  end, `review@60` at 20 replicates as expected). Measured `C=1` 0.24 s, bootstrap 4.7 / 29 s, one
  SuperLearner fit 155 s: D3 22.4 CPU-h (phase A, 4 shards of 5.6), 62.8 with E2. Plan rev 4.1:
  m1-m5 fixed, rule 3 statement corrected (ct_equal100), truths by quadrature. Probe
  `m1_boundary.py` (no fits).
- 2026-12-10: F5 D5 ran (phase A, SL, phase B). Selected b = 0, F = 20, F_is = 160; calibration
  keeps b = 0; twin test no trigger. Rule 1'/4' reconciled (different null and level, no bug).
  Result write-up and exploratory per-law readings of the committed units (`d5/result/`, plans
  1126f4ec; nothing rerun). Constants set in cleverly-tmle 7850bdf692 with TODOs pointing to d5.
- 2026-12-10: F5 D6 declared (`fixes/F5/d6/`: code, 12 tests passing, declaration, smoke, precheck,
  runner brief with `RUN` unset). Library: cleverly-tmle 7985598c28 and 606979f13b
  (`CLUSTER_ARM_*` constants and `ArmCount`, with TODOs citing D6; test_arm_leverage passes 46). The
  smoke ran 1200 fits in 54 s with 0 errors and 0 violations. Nothing launched.
- 2026-12-10: F5 D6 amended per the design review (A: stratum-gated rules 1-2 with A0 guard; B: A3
  = allowance 4, no transfer; C: twin margin 0.015; D: OC re-run plain and shrunk; F: wording).
  cleverly-tmle f07a51ada9 (TODO comment names A3; test_arm_leverage parametrised over A1-A3, 47
  pass); `test_d6_select.py` 15 pass. Smoke re-run (1200 fits, 49 s, 0 errors, 0 violations,
  0.15 s a fit). About 0.4 CPU-h for OC and smoke. Nothing launched; `RUN` unset.
- 2026-12-10: F5 D6 run (4 runners, ~35-41 min each) and selection: SELECTED A2. tmle 94f84a48bb,
  1fe9d85bfe set the constants (test_arm_leverage 47 pass; cluster/summary targeted tests: same 16
  failures as the base, none new).
- 2026-12-10: F5 registered `sparse-arm-support` declared at cleverly-tmle 15518d45bc (design
  tests 9 pass; provenance, seed-roots, tiers and arm-leverage tests pass); smoke 4 reps a core
  cell and 1 SL fit, 0 errors, parity 0, safety 0 mismatches, C4 drop 0.5 / width 1.09. Runner
  brief written with `RUN` unset. Design review next.
- 2026-12-10: Regen brief design review fixed (B1-B3, M1-M8, m1-m6) in `fixes/regen/`: OVB, OVB-plugin
  and riesz_weak_overlap unconditional (OVB-plugin measured ~25 core-h, was 228); Docker rows local
  (cloud dockerd starts but R images fail to build: CRAN blocked); sklearn<1.10 pin and RUN checks
  in every set-up; env files, PID/done polling, scoped checkpoints, push retry, red-verdict rule,
  asymmetric refresh step. M6 dropped riesz_direct (reproduces; no Riesz label column). M7 V3-vs-V0
  byte check added lmtp_clustered_ltmle to S1. Total ~2,081 core-h; F5/regen-inventory.md historical.
  Nothing launched.
- 2026-12-10: Confirming review applied (plans 3b952a27). Regen: J in ENVF, done-check import,
  shard out-wip push and same-O resume, `_lock` excluded and removed, worktree prune, RSLUG guard
  for few-cluster-confirm, local CK under LOCALAPPDATA, inventory counts (57/28/16). D7: Eric's
  0.945 recorded, contingency dropped, `--pool-null` gated; D7 RUN pinned at 3b952a27. Regen RUN
  9029c60e = tmle head. Nothing launched.
- 2026-12-10: D7 selected F_att=24; re-pin drafted and reviewed (review 1); 0.2.12 prep PAUSED
  at 21:00Z per Eric, handoff above. 0.2.11 regen continues.
- 2026-12-10 22:36Z: regen A3 (omitted_variable_bound_plugin) received, rc 0, tmle b90f1578; collected
  onto tmle claude/project-thread-rnoq4v as 18ea8056 (design/reading tests 51 pass). Collect each
  results commit there as it reports (brief "After the runners" step 3).
- 2026-12-11 00:10Z: regen S1 received (15/20 rc 0, collected onto tmle rnoq4v, head a36a7e6b).
  Five rows stopped in the property phase on two harness bugs, fixed in tmle 48b65a74 (joint
  control statistic now on the normal scale under a t reference; CV preflight times the
  leverage multiplier; witness tests in test_simultaneous_cells.py; provenance note). Rerun
  brief `fixes/regen/rerun-1.md` (runner S1R, 5 rows, ~7.3 core-h) requested. Other runners at
  9029c60e may hit the same two checks (e.g. S2 band_t_reference): batch those into rerun-2.
- 2026-12-11 04:10Z: S1R received: cvtmle_fold, zepid_cvtmle, default_bands, multi_arm_tmle3
  rc 0, collected onto tmle rnoq4v. tmle3_stratified rc 1 on a third harness bug (necessity
  control read std_error on constant-arm replicate 829), fixed in tmle ded3efe5 with a witness
  test in test_interval_audit.py. Rerun brief `fixes/regen/rerun-2.md` (runner S1R2, 1 row)
  requested. Further same-class failures from other runners go to rerun-3.
- 2026-12-11 04:25Z: S1R2 received: tmle3_stratified rc 0 at ded3efe5 (12 min), collected onto
  tmle rnoq4v (a585fcbc). Full regen replaces the record's earlier band-rerun `composite`
  manifest, as expected. All of S1's 20 rows are now collected.
- 2026-12-11 05:00Z: L-A2 (local) failed at its last step on the Windows map-release defect
  (WinError 32; fixed on main 9391a58e, not in RUN). Wrapper `fixes/regen/windows_map_release.py`
  applies main's fix in memory, tree and key unchanged, same bytes (checked). runner-brief.md
  section "Local rows on Windows": L-A2 reruns from its checkpoints; L-D1..D4, L-A1 use it from
  the start.
- 2026-12-11 06:30Z: L-A2 collected onto tmle rnoq4v (1ed83d41). Targeted unit tests then
  found two stale clustered-SE unit tests from F1 V3 (expected de-meaned J var(S_g)/n^2; now the
  delete-one-cluster jackknife on size shares), fixed tmle 1486f13c. L-A2's record is RED: the
  drtmle agreement fails pd_known_arms_one_step on se_gap (0.0043 vs 1e-4), exactly the F5
  leverage factor sqrt(1.0076). Harness gap of the same class as S1's bug 1; fixed tmle daf64b25
  (subject rows carry the multiplier; agreement divides it out; bound unchanged; witness test).
  Rerun brief `fixes/regen/rerun-3.md` (local L-A2R, full refit, ~10 h) requested. Note for the
  implementation review: a withheld clustered weighted estimate keeps its builder's one-per-row
  centring for plugin_std_error (restamp_cluster_reference re-centres only shown intervals).

### 2026-12-11 10:40Z: local joint-control crash, rerun-4

- Collected L-D1 `drtmle_stratified` (tmle 150060010d, cherry-pick of b9aae2bb).
- L-D1 `drtmle_mar_multi_arm` and L-D2 `adaptive_iptw` crashed on the joint-control assertion
  at RUN 9029c60e. Cause: the local queue ran without 48b65a74 (`_normal_equivalent`), the fix
  the cloud S1 reruns already carry. No new code; all remaining local rows move to
  RUN daf64b25 (rerun-4.md). Scan at daf64b25: 2,400/2,400 multi-arm calibration fits read the
  critical value exactly at both limits of every estimand.
- Lesson: when a harness fix lands mid-regen, re-pin every queued runner that has not started.

### 2026-12-11 11:45Z: C4 collected; replicate_weight_tmle red, rerun-5

- C4: `riesz_point` (tmle c3b11fc3ee) and `riesz_weak_overlap` (f98b6b4a36) rc=0, cherry-picked
  to tmle `claude/project-thread-rnoq4v`.
- `replicate_weight_tmle` (C3 + C4 merged, tmle 80ef1e30cf) RED: every linearized BRR cell
  se_ratio 1.12-1.29 (was 0.97-1.02 pre-F5); refit cells unchanged. Cause: the linearized route
  reads a design-df t AND took the clustered F5 multiplier (1.12-4.06; cluster Kish count + kappa).
  Simulation (1,500 reps): no multiplier 0.98-1.01; row-level count without kappa 1.00-1.10.
- Fix tmle aba633e7cc: a replicate variance (linearized or refit) takes the df cap + label only.
  Tests test_arm_leverage / test_replicate_weights updated (t11 rewritten with mutation control;
  t13 stale "effective clusters" wording). Card to Eric cmsg_01SGEzGjUnRawkmyRzYxJfL95Mchx615VpBBPqNuVCKSt5
  (recommend "Df cap and label only"). rerun-5.md: C3R/C4R at RUN aba633e7cc, branches -r5.
- Pre-PR item: tests/unit/test_composite_missing_data.py
  test_each_composite_kind_supplies_an_influence_curve_interval[drtmle+composite] fails on this
  branch before and after the fix (status sparse_arm_plugin, test expects influence_curve):
  stale against F5, fix with the implementation review.
- 15:35Z C3 collected: `refuter_calibration_point` rc=0, all 27 property rows pass (tmle 9156eeb079,
  cherry-pick of c891525964). C3's replicate_weight_tmle shard s1 (at 9029c60e) is superseded by rerun-5.
- 16:45Z L-D1R collected: `drtmle_mar_multi_arm` rc=0 at daf64b25, 22 property rows, all
  performance and equivalence rows pass (tmle 46be711f33, cherry-pick of 8a322d69). Eric chose
  "Df cap and label only" for the replicate fix 15:34Z.
- 21:40Z P6 (property shards 48..55) done: 71/71 keys, rc 0, plans claude/x151-regen-property-P6
  ce313cdb, 68.9 CPU-h; 15 keys report lost > 0 (check at combine). P4 hit its 2h launch cap at 75 keys
  (6ad380357); told to resume from checkpoints.
- 22:30Z C3R (replicate_weight_tmle s1 at aba633e7cc) done: plans -s1-r5 686764ab93; C4R merges.
  P11 (shards 88..95) done: plans claude/x151-regen-property-P11 0fa46f19, 69.9 core-h, 12 rows lost > 0.
- 23:40Z P1 (shards 8..15) done: plans claude/x151-regen-property-P1 b3a58c76f8b0, 49 keys, 70.8 core-h,
  9 rows lost > 0. Property runners done so far: P1, P6, P11 (P4 resuming).
- 12-12 00:45Z P10 (shards 80..87) done: plans claude/x151-regen-property-P10 0c435305f, 56 keys,
  ~72 core-h, 14 keys lost > 0. Property done: P1, P6, P10, P11.
- 00:57Z P2 (shards 16..23) done: plans claude/x151-regen-property-P2 a22fab16e, 48 keys, 73.2 core-h,
  7 keys lost > 0. Property done: P1, P2, P6, P10, P11.
- 00:58Z P4 (shards 32..39) done: plans claude/x151-regen-property-P4 c3ea837ba, 80 keys, 73.5 core-h,
  14 keys lost > 0. Property done: P1, P2, P4, P6, P10, P11.
- 01:36Z P7 (shards 56..63) done: plans claude/x151-regen-property-P7 776c5f6a, 60 keys, 81.0 core-h,
  11 keys lost > 0. Property done: P1, P2, P4, P6, P7, P10, P11.
- 01:38Z P9 (shards 72..79) done: plans claude/x151-regen-property-P9 8b04081ed, 56 keys, 76.4 core-h,
  8 keys lost > 0. Property done: P1, P2, P4, P6, P7, P9, P10, P11 (left: P0, P3, P5, P8).
- 03:15Z C4R collected: replicate_weight_tmle GREEN at aba633e7cc (tmle 9bde4c5c4a, cherry-pick of
  c765f90632): 56 property rows + 3 performance rows, none failing; linearized BRR se_ratio 0.966-1.017.
- 03:50Z P0 (shards 0..7) done: plans claude/x151-regen-property-P0 7cacedf1fd, 62 keys, 81.4 core-h,
  14 keys lost > 0. Property done: P0, P1, P2, P4, P6, P7, P9, P10, P11 (left: P3, P5, P8).
- 04:45Z S2 collected 5/6 (RUN 9029c60e; tmle fbd6e05314..adba83a59f): stratified_drtmle_foldwise,
  small_sample_wald, marginal_bound_limit_coverage, drtmle_foldwise, drtmle_foldwise_n1500. All
  performance rows pass. small_sample_wald has 19 failing property rows, every one also failing in the
  pre-regen record (diagnostic controls, reported cells, 4 heldout_coverage cells); 5 cells moved
  fail->pass; none moved pass->fail. Check its verdict gate at the implementation review.
  band_t_reference rc=1 on the joint-control t-vs-z harness bug (fixed 48b65a74): rerun-6.md, runner
  S2R at RUN aba633e7cc.
- 06:50Z S2R (band_t_reference at aba633e7cc) rc=1: package skips its band over a constant arm cell
  (crossfit_strata reps 1395, 5506, V=2|A=1); t_band_rows raised instead of the study's sentinel.
  Harness fix tmle 2198ab0f6d; rerun-7.md runner S2R2. Pre-PR item: test_band_cell_mapping t14 fails on
  the branch (regen'd tmle3_stratified strata__simultaneous_band, unmapped, now passes; test asserts
  False) - decide at implementation review.
- 07:35Z P3 (shards 24..31) done: plans claude/x151-regen-property-P3 a62446b7, 62 keys, 86.4 core-h,
  12 keys lost > 0. Property done: P0, P1, P2, P3, P4, P6, P7, P9, P10, P11 (left: P5, P8).
- 09:10Z S2R2 (band_t_reference at 2198ab0f6d; tmle 75d10a00cc on -r7) rc=1, gates failed: reps 1395,
  5506 lost as non-finite (pointwise joint control statistic was inf when an estimate reports no
  plug-in interval), which failed crossfit_strata__normal_reference_control (5598 reps). Fix tmle
  b9de19ae53 (finite refused-band sentinel); rerun-8.md runner S2R3 at that RUN. Pre-PR item:
  tests/unit/test_study_seed_roots.py test_a_rerun_draws_from_a_fresh_root fails for 6 regenerated
  records on shared seed roots (small-sample-wald, fold-targeted-cvtmle, weighted-tmle, multi-arm
  tmle/ctmle-selector/ctmle-oat); the regen keeps its declared seeds by design - decide the
  SHARED_ROOTS treatment at the implementation review.
- 11:05Z S2R3 (band_t_reference at b9de19ae53) GREEN: 77/77 property rows pass, 0 lost replicates;
  collected to tmle rnoq4v 42996262aa (cherry-pick of 546a91638d). S2 complete. Evidence page
  band-t-reference.md Result table is stale (test_the_main_result_table_is_the_committed_reading) -
  fix in the evidence-pages step. Left: P5, P8, C1, C2, S3, F, local L-D2..D4, L-A2R, L-A1.
- 12-12 ~23:30Z runner F triaged. Few-cluster rows (few_cluster_floor_ltmle, _arm_means_ltmle,
  _crossfit_ltmle) failed harness checks reference_df == J-2: F1's effective-cluster df
  max(K_df-2,1) lies below J-2 at unequal cluster sizes (leverage None on those fits, so not F5).
  Fix tmle 7cb27a80ae (within_cluster_df helper in 7 harnesses + witness tests; stale pre-F1 tests
  updated; provenance-revisions entry). learned_rule_stacked collected (tmle 7b31d2e0b3).
  few-cluster-confirm passed (112/112 adequate; NOTE.md). continuous_time_longitudinal DROPPED from
  X151: no clusters, no point-TMLE arm, so F1/F5 cannot move it; its red cont_cf row (1.0468) is the
  Fix-21 row reproduced at a commit before X171-F7's window fix, and main's 627986d3 record passes.
  rerun-9.md: C1R, C2R, FR (3 few-cluster rows), S3R at RUN 7b31d2e0b3 on -r9 branches; P5R, P8R
  resume at 9029c60e on their original branches. Pre-PR (predate 7cb27a80ae; F1/F5 SE change):
  test_few_cluster_fold_variance_design positive-arm variance, test_few_cluster_arm_means_design and
  test_few_cluster_floor_stacked_design witness _se_over_sd 3.63 > 3.0.
- 12-13 ~04:00Z L-D2 COLLECTED (local, RUN daf64b25): adaptive_iptw, drtmle_composite,
  drtmle_oat_per_arm_strata_missing, drtmle, drtmle_oat_per_arm, multi_arm_drtmle cherry-picked to tmle
  rnoq4v (tip 212cd1ea33). Every study's failing-row set is identical to its prior record (no new or fixed
  reds); multi_arm_drtmle solver flags identical (5 score_max > 3e-6, max 1.18e-4). Pre-PR: 30 stale
  committed-artifact readers newly fail (`-k "drtmle or adaptive_iptw"`: test_adaptive_iptw_repeats_design 6,
  adaptive_iptw_study_design frozen-pilot draws 1, test_band_rerun 2, test_interval_audit 4,
  test_method_evidence 17 for canonical-drtmle / canonical-multi-arm-drtmle / composite-missing-drtmle);
  plus 72 older failures from earlier collected records. All fixed in the evidence-pages step.
  Still waiting: rerun-9 runners (C1R, C2R, FR, S3R, P5R, P8R) and local L-D3, L-D4, L-A2R, L-A1.
- 12-13 ~05:10Z FR COLLECTED (RUN 7b31d2e0b3): few_cluster_floor_ltmle, few_cluster_arm_means_ltmle,
  few_cluster_crossfit_ltmle cherry-picked to tmle rnoq4v (be22fa5acd). New red: floor_ltmle
  unequal40 j4 t_reference (all-draw 0.944 -> 0.879; 377/4000 draws withheld as K_eff < 3; shown
  0.982). Arm means: new reds j4 always/never t_reference; old reds j4 control, j5-j8 cleared.
  Measured floors: contrast 4 -> 5, arm means 9 -> 5. Eric's card 12-13 04:38Z: "Apply both"
  (tmle 3da9abd26f: constants, ledgers, COMMITTED_CELLS, floor-pinning tests; snapshot test pins
  PR 1's longitudinal floors; survival status witness takes F1 df tolerance). Impl review must
  confirm the arm-floor lowering. Docs owed (evidence-pages step): user-guide/longitudinal.md:400,
  roadmap.md:617, validation-grid rows 63/67, few-cluster-cross-fitted-longitudinal-tmle.md:7,
  few-cluster-floor-cross-fitted-ltmle.md (186, 450-453). Pre-PR (pre-existing, F5):
  test_estimand_floor_snapshot 10 point configurations move ate influence_curve -> sparse_arm_plugin,
  not admitted by explained_move. Still waiting: C1R, C2R, S3R, P5R, P8R, local L-D3, L-D4, L-A2R, L-A1.
- 12-13 ~06:50Z local L-D3 both rc=1, harness only: two_phase_tmle full run handed over no samples, so
  the txshift reference phase had no inputs (fix tmle 4be7f710c6: regenerate.py
  _full_run_reference_inputs re-draws them; smoke reference prefix cut to the replicate count);
  ltmle_few_cluster hit the J-2 df assert (already fixed 7cb27a80ae). rerun-10.md: L-D3R at 4be7f710,
  queued after L-D4. L-D4, L-A2R, L-A1 stay at daf64b25.
- 12-13 ~07:10Z L-D4 partial: tmle_mar_attributable collected (tmle 33ecf44ebe, 0 property fails).
  tmle_mar_arm_indexed_cvtmle rc=1 on gates (record complete at 7a943ac9 on
  claude/x151-regen-tmle_mar_arm_indexed_cvtmle-r4, NOT cherry-picked): interval_calibration
  l3_ate_low / l3_rr_low learned_nuisances SE-ratio CI upper 1.0714 / 1.0737 > 1.07; estimates identical,
  F5 raised SE 0.45%; coverage 0.957 / 0.9605 in band. Card to Eric
  cmsg_01SGEzGjUnRawkmyRzYxJfL9DS2nAHNXjtUMrA4VocFUw1 (rec: accept as X151-F5 red cells until the
  validated F5 in 0.2.12 + docs note). If accepted: cherry-pick 7a943ac9, add both cells to red_cells.py
  under X151-F5. Still waiting: C1R, C2R, S3R, P5R, P8R, local ctmle_derivative/ctmle_sequences (L-D4),
  L-D3R, L-A2R, L-A1.
- 12-13 ~10:15Z L-D4 done: ctmle_derivative (21/21 pass) and ctmle_sequences collected (tmle d04a8f6ef9,
  43da3fd8b3). ctmle_sequences' one red, selector_necessity/learners_collaborative, is the declared X16
  red already in red_cells.py (same estimate/SE as before; coverage moved 0.949 -> 0.969 with the CI
  change). L-D3R (rerun-10) started. Still waiting: C1R, C2R, S3R, P5R, P8R, L-D3R, L-A2R, L-A1, and
  Eric's arm_indexed card.
- 12-13 ~15:30Z S3R partial (13/30 at 7b31d2e0b3): 10 rc=0 rows cherry-picked (tmle 6e742d0390); S3R
  relaunching its 17 unfinished rows. 3 rc=1 harness stops fixed (tmle 76288f0616 refuter_sampled
  F5 label; 2bb34771ae few_cluster_fold_variance F1 withheld df; 81dc61a847 fold_evaluated_strata
  constant-arm SE + stale stored-curve witness; provenance entry). rerun-11.md (S3R2 at 81dc61a847)
  requested. C1R out of disk (card cmsg_01SGEzGjUnRawkmyRzYxJfL92hK2TDBded5k7HhRdC1GTr).
- 12-13 ~15:40Z FINDING (F5 x clusters): few_cluster_floor_stacked has 64 fails. Reference SE ratio 0.93-0.99
  pre-F5 -> 1.06-1.43; refit of 25 draws/cell shows F5 multiplier is the whole jump (median 1.70 at
  equal10 J=8, 1.85 unequal J=8, 1.20 at J=30). Treatment is cluster-assigned there; D6's law varied
  treatment within clusters (ICC 0), so the clustered factor was never tested on cluster-assigned
  designs, where CV3 already carries cluster leverage. iid_t_control and candidate_pooled fails follow
  from the inflated positive. Separately unequal j4 withholds 794/4000 (F1 lead, K_eff<3): all-draw
  coverage 0.79 (F1 by design). Card cmsg_01SGEzGjUnRawkmyRzYxJfL98P9Reb2fGt9p5q686jupkM: [rec]
  cluster-assigned fits take label + df cap only (no multiplier), rerun ~6 clustered rows (floor_stacked,
  arm_means C1, floor_tmle C2, clustered_unequal_cvtmle, fold_variance, + check others); or ship as is.
- 12-13 16:10Z CORRECTION to the F5 x cluster finding: few_cluster_floor_stacked's laws (and the
  few-cluster-point-estimands laws) draw treatment per ROW, so it varies within clusters; the first card's
  "cluster-assigned" premise was wrong and that card is withdrawn. Cause: F5's clustered term kappa=2.42
  (D6, ~100-cluster laws, where F1's df was large) prices the small-c t penalty that F1's t at K_eff-2
  already prices at few clusters; with CLUSTER_ARM_TRANSFER False the multiplier is 1+(4.42)/c_fac.
  The property shards (P0-P11, plans branches claude/x151-regen-property-P*) show the same: plain
  ate/ey0/ey1 on equal10/unequal_informative have SE ratio 1.21-1.42 at J<=10 (1.06-1.09 at J=39),
  coverage 0.95-0.98, all passing their one-sided t_reference gate. New card
  cmsg_01SGEzGjUnRawkmyRzYxJfL9QnUnnj7DnEA9eJSVFrT5Tx: (rec) ship as is, own floor_stacked reds under
  X151-F5 with a docs note, fix in 0.2.12 by a declared selection study / alt: unstudied rule (label+df
  only where the cluster df binds) + rerun P0-P11 and ~6 clustered rows (~1,100 core-h, ~3 days).
- 12-13 15:53Z Eric chose "Ship as is, own reds, fix in 0.2.12" (card cmsg_01SGEzGjUnRawkmyRzYxJfL9QnUnnj7DnEA9eJSVFrT5Tx).
  Owed before the PR: register few_cluster_floor_stacked's reds (and any other F5 few-cluster width reds)
  owned by X151-F5 in red_cells.py, a docs note that few-cluster arm intervals are conservative under F5
  (SE up to ~1.4x at J<=10), and a 0.2.12 item: declared selection study for the clustered term at few
  clusters (kappa vs F1's K_eff-2 t).

### 2026-12-13 16:40Z: arm_indexed registered; band-rerun list; red-cell ledger triage

- tmle 0b690d0937: the arm_indexed_cvtmle record (Eric 15:53Z accepted its 2 interval cells as
  X151-F5 reds). tmle 7fbea6aed4: `band_rerun.REGENERATED` lists the nine X151 full regens
  (adaptive-iptw, canonical-multi-arm-tmle, canonical-stratified-tmle,
  clustered-cross-fitted-ltmle, composite-missing-drtmle, ctmle-oat-per-arm,
  default-simultaneous-bands, mar-attributable-tmle, multi-arm-mar-drtmle,
  stacked-mar-arm-indexed-cvtmle) and deletes the 3 stale `band_rerun/complete-rerun.json`
  sidecars. `test_band_rerun.py` + `test_study_provenance.py` pass (needs a NON-shallow clone:
  a shallow one fails every ancestry check). Evidence pages owed: default-simultaneous-bands.md,
  randomized-multi-arm-missing-outcome-dr-tmle.md and observational-missing-data-dr-tmle.md
  still cite the deleted sidecars.
- Red-cell ledger (`red_cells.findings`, 111 findings at 7fbea6aed4). Do the ledger ONCE after the
  last record lands; this triage is the starting point:
  - Owner X151-F5 (over-wide intervals; Eric's 15:53Z ship-as-is choice): few-cluster-floor-stacked
    88 unowned reds (t_reference, iid_t_control, cluster_jackknife candidates, truth row SE ratio
    1.64); clustered-unequal-cvtmle cluster_robust (SE ratio 1.05-1.11) and its iid control (joint
    clause); stacked-mar-arm-indexed-cvtmle 2 cells (study must move to `reporting`).
  - learner-assessment-reassignment truth L1/ate: SE ratio 1.041 -> 1.135, coverage 0.958 ->
    0.986, n=1000, unclustered. F5 widening on Kish-small arm weights (heavy-weight law). NOT a
    cluster case: confirm the cause at impl review, then owner X151-F5 (conservative).
  - Pending reruns: adaptive-iptw-pairing hook agreement (L-A2R).
  - canonical-stratified-drtmle paired ate[V=2] underpowered calibration leg (0.0618 vs 0.05):
    check against the prior record at impl review.
  - Stale owners to drop (now green): multi-arm-ctmle-selector x2, stratified-drtmle truth,
    stratified-tmle x3, ctmle-derivative truth, few-cluster j4 t_reference x3, multi-arm-mar-drtmle
    ate calibration, small-sample-wald lognormal06_ey1, stratified-drtmle-foldwise (owner +
    exception).
- C1R: disk full (40 MB); its safety check refuses deleting its plans clone. Eric 15:58Z: free disk
  another way (caches, pushed tarballs, temp files), then finalize from checkpoints.

### 2026-12-13 17:20Z: S3R partial 2 collected

- S3R 26 of 30 rows done. The 13 new rows are cherry-picked to tmle `claude/project-thread-rnoq4v` `fb828d6ec1`.
- `case_control_known_prevalence` rc=1: the gated `case_control_design_ii_j2_{ate,ey1,rr}` interval cells have SE ratio 1.039-1.048 (CI upper bounds 1.071-1.083). The prior record had 1.00-1.01. Empirical SE is identical and only `mean_std_error` grew, so this is F5 over-width from known heavy weights.
- Card `cmsg_01SGEzGjUnRawkmyRzYxJfL9Ex5ZWpddoa49s2pDaHL6Pc` asks whether X151-F5 owns this and the learner-assessment-reassignment reds (recommended) or whether known design weights are exempted now.
- S3R is relaunching the 4 rows left: `learner_assessment_point` (resume) and the three `ctmle_oat_per_arm_parametric*` rows, at the same RUN `7b31d2e0b3`.
- 17:25Z S3R2 (rerun-11) all 3 rows rc=0, no reds: fold_evaluated_strata, few_cluster_fold_variance, refuter_sampled cherry-picked (tmle `7634036224`).

### 2026-12-13 17:50Z: C1R few_cluster_arm_means collected

- C1R `few_cluster_arm_means` rc=0, collected to tmle `35fe42bf05`. Its content is identical to runner commit `1430f0a3c7`. The run log is on plans branch `claude/x151-regen-few_cluster_arm_means-r9` `a43dda6a06`.
- 21 positive cells are red, all `few_cluster_reference` `t_reference` cells at J=4 (and two at J=5). 16 of them were red in the prior record too, and 5 are new (`unequal_informative` j4 ey0/ey1, known and estimated).
- The cause is that withheld draws count as uncovered, together with F5 over-width:
  - F1 now withholds draws with fewer than 3 effective clusters (`no_cluster_variance`): 1,052 of 5,985 at `unequal_arms` j4, against 0 before.
  - On the draws that report, coverage is 0.96-0.98 (before: 0.91-0.94), and the SE ratio is 1.3-1.8.
  - So the intervals are not anti-conservative. The lower all-draw coverage is F1's refusal working as designed.
- Ledger owners: X151-F5 for the over-width, as with floor_stacked. The J=4 withholding is the F1 refusal, so name X151-F1 in the CLAIMS reason. Check the existing few-cluster j4 owner entries for these cells at the ledger step.
- Runner note: the few-cluster finalize spool needs about 6 GB of disk beside the checkpoints and about 9.7 GB of RAM.
- 19:25Z S3R partial 3: learner_assessment_point resumed but made no progress in 2h (stuck at "reusing 16 checkpointed replicates"). Told S3R to run the 3 ctmle_oat_per_arm_parametric rows detached (nohup setsid, short polls), then relaunch learner_assessment_point detached with a CPU watch. If it hangs, it captures py-spy stacks and reports without retrying.
- 22:43Z Eric chose "Own as X151-F5, fix in 0.2.12" for the unclustered over-width (case_control_known_prevalence j2 cells, learner-assessment-reassignment L1/ate). Register both as X151-F5 owned reds at the ledger step; they join the 0.2.12 F5 study.

### 2026-12-22: F18 step 7 read, verdict FAIL

- The registered run failed its safety check only. Cause, review and options: `fixes/F18/step7/result.md`.
- The library PR branch is `claude/x151-f18-pr`. Eric chose to ship with a stated exception, with no rerun; X313 owns it. The branch registers the FAIL and needs a review of its new code before the PR opens.
- When that PR merges, message the release, re-run, batch B ("Fix support reasons and labels (batch B)") and "Fix repeated-band critical values (X228, X229)" threads: each waits on it. The PR body names X228 (EFA-045), which its `median_bands` fix closes.

### 2026-12-22: library PR 1257 opened

- Reviews: the record is sound. One blocker: the calibration repairs a wrong propensity twice in `DRTMLE`. It is off there now, and a re-check of the code found no blocker.
- `DRTMLE_scale` refitted at the shipped setting: `fixes/F18/step8/drtmle-raw/README.md`. It runs short (ATE 0.929), almost always without a label. X314 owns it.
- `fixes/F18/step8/` holds the PR body, the registration scripts and the paired probes behind the ledgers.

### 2026-12-22: PR 1257 merged at `4940e26bc9f`

- The release, re-run, batch B and X228 threads are told. The 0.2.12 notes must carry the FAIL and the exception.
- `close-row X151` was prepared and stopped: the re-run works from `fixes/regen/screen/`. What is left is registration of 16 studies (branches `claude/x151-rerun-<directory>`), the ledger move of `drtmle_stratified`, and a new witness draw for the arm-means and stacked design tests. `few_cluster_point_estimands` is on hold.
- When the row closes, `rows/X313/scope.md`, `rows/X314/scope.md`, `rows/X54/plan.md`, `rows/X54/plan-review-7b.md` and `handoffs/queue.md` still name its files.
