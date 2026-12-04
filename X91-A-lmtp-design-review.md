# X91 part A: design review of the `lmtp` comparator (queue item 66)

Reviewer: Opus 5.5, medium effort, 2026-12-02. Subject: cleverly-tmle branch
`claude/project-thread-id4q1z`, commits 552bee53 (declaration), 270a2f04 (remediation),
8573d1b2 (re-review minors).

## Design

R `lmtp` 1.5.4 TMLE, reference-only on the committed rows of `eliminated-competing-events`,
pairing `ltmle_time_varying` (all 2,800 replicates, n = 16,000) under G1 (estimate and SE within
1e-6). Death enters `lmtp` as composite censoring `1{C_t = 1, D_t = 0}`, `compete=NULL`.
Saturated per-node ratios from the sample's cell frequencies are supplied; outcome regressions
use `lmtp_saturated_learner.R` (cell means, unseen cell = the plan followers' mean). The
crossfit scenario is unpaired (pooled vs training-fold fluctuation) and the hazard scenario is
unpaired (no hazard TMLE in `lmtp`). With saturated nuisances the fluctuation is zero, so G1
carries no targeting claim; `canonical-ltmle-competing` pairs the targeting step on this law.
Mutations (stage 1 smoke of the brief): `total_effect` (moves the estimate), `drop_death_factor`
at node 2 (moves the SE about 8e-3).

## Review 1 (552bee53): fix first

1. Blocker: the learner refused 0/1 cell means, failing about 11% of replicates. Fixed: `lmtp`
   clips; largest estimate move 2.73e-7 over all 2,800 (mirror sweep), SE 3.4e-9.
2. Major: `drop_death_factor` without `e_1` tripped the adapter's fatal first-node screen.
   Fixed: node 2 only; a test checks the screen for every input.
3. Major: nothing ran the mutations. Fixed: brief stage 1, verdicts read from `parity.csv`.
4. Major: provenance test failed on the new imports. Fixed: declared result-neutral gaps; the
   manifest gained the pending `comparator` block; grid and page carry the pending label.
5-9. Minors adopted (edge replicate pinned with a stated SE tolerance) or accepted (crossfit and
   hazard unpaired; the correlation screen shares structural zeros).

Found by the row thread's full mirror sweep, missed by review 1: on about one replicate in nine
an unseen node-2 cell took the pooled mean in `lmtp` and the followers' mean in the subject
(gap 1.4e-3 at replicate 1538). Fixed with a per-plan follower rule in the learner, checked
against the Python shift columns on every row.

## Review 2 (270a2f04): clean

Minors adopted at 8573d1b2: a fatal guard on the treatment columns of each design; replicates
1538 and 541 pinned in the unit test; brief notes the expected 2e-7 to 3e-7 maximum on the plain
smoke and the follower self-check.
