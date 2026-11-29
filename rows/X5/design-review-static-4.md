# X5 mediation-static: design review static-4 (fixes 6dd2ec9..9058ca0)

## Verdict

**No blockers. Two should-fix items, both small. Queue once they are fixed.** If the
coordinator accepts the reasoning under S1, the design can queue as it is. Neither item
changes an R, a cell, a seed, the estimator or the engine pilot (eab8eed), and neither
invalidates any pilot output.

- **S1.** `ready()` accepts a confirmed calibration departure when it has a `DIAGNOSED` note.
  The declared exit (N2) allows no such state at declaration time.
- **S2.** The declared run reading for a cleared row below the bar paraphrases "Red cells"
  but drops two of its conditions.

Three nits are optional.

Probe: `sim.py` in this directory. It uses numpy and scipy only and imports no project code.

## Verified

### The two-stage rule (`sizing.calibration_decision`, `followup_laws`, `departures`)

- **Well defined.**
  - Stage 1 runs at 4,000 draws, where SD = sqrt(0.572/4,000) = 0.01196.
  - The family-wise z is 3.5603 (Bonferroni over 27 rows), so the confirm threshold is 0.0426.
  - The per-row 99% threshold is 0.0308. The zone is 0.0308 < |ρ̂ − 1| ≤ 0.0426, and it
    sends the row's law to the follow-up.
  - At stage 2, every row of each followed-up law is re-read on 16,000 pooled draws. The
    threshold there is 0.0213 (SD 0.00598), and the family stays at 27.
  - A stage-1 departure stays confirmed. Duplicates are removed with a set.
- **Pre-declared.** The rule sits in the module docstring, `sizing` and `_calibration_outcome`.
  The thresholds come from `bonferroni_z` and `Z99`. Nothing reads a pilot.
- **Consistent with the guide.**
  - It agrees with guide/studies.md "Sizing": size at target, extend, then diagnose a
    confirmed departure.
  - The extension now always runs (N1). That is a superset of "extend any arm below 0.90".
  - The follow-up is a further pre-declared extension, not a third state.
- **The follow-up stage itself.**
  - It runs replicates 4,000 to 15,999 of `x5s-calpilot`, which are disjoint from stage 1.
  - The pooled stage-2 rows reuse the stage-1 draws, with the bootstrap tag
    `x5s-calpilot-bootstrap-16k`.
  - `read_raw` keys records by (mode, law, cell, replicate), and stage `s` reads only
    `replicate < top`. A count of exactly 4,000 or 16,000 therefore implies exactly the
    intended replicate set.
- **Pass rates in the design test.** I recomputed them independently and vectorized
  (200,000 sims each, within-law correlation 0.5, layout S 9 / Sv 6 / S0 6 / S_cont 6, S_iie at
  index 4).

  | case | my sim | declared | review 3 |
  | --- | --- | --- | --- |
  | clean | 0.988 | 0.989 | 0.987 |
  | S iie 0.97 | 0.507 | 0.506 | 0.511 |
  | S iie 0.96 | 0.197 | 0.200 | 0.204 |
  | S iie 0.95 | 0.042 | 0.044 | 0.046 |

  - The follow-up triggers on 19.3% of clean pilots.
  - The test models the pooled draw correctly: `(one + 3·more)/4` has SD sqrt(c/16,000) and
    keeps the within-law correlation. It is deterministic (fixed seed), with a tolerance of
    0.01, which is about 2.8 MC SE.
  - The docstring's run-family figures recompute: 0.972, and 0.779·0.973 = 0.758,
    0.473·0.973 = 0.460, 0.183·0.973 = 0.178.

### The exact-count gate (B2)

- `_complete` requires the full label set of the law and `draws + refused` equal to 4,000
  (stage 1) or 16,000 (stage 2) on every row. The follow-up is checked only for the laws it
  names.
- A stage-2 table that is partial, or for a law that was not named, cannot clear anything.
- An incomplete follow-up stays in `owed`, so `ready()` refuses, whatever it reads from the
  partial rows.
- The guarded CSV coverage test checks both stages.
- The tests cover a 3-draw smoke, a missing row and a 9,000-draw follow-up. All are real
  witnesses.

### The declared run reading for cleared rows below the bar

- It is present: `calibration_below` carries no gate and no declared probability, and the
  text gives the guide's reading.
- `CALIBRATION_REPORTED` is gone everywhere. S1 of review 3 is resolved.
- The wording is incomplete; see S2.

### The six nits

- **N1.** Done. `calibration_owed` is non-empty without the extended table, and the test
  covers it.
- **N2.** Done in the docstring. But see S1: the code does not enforce it.
- **N3.** Done. An empty note, or a key outside `flagged` and `calibration_flags`, is refused
  (tested).
- **N4.** Done. A calibration R of `None` is refused (tested).
- **N5.**
  - No line in the X5 modules or the design test exceeds 100 characters.
  - The costs recompute: stage 1 is 4,000 × (0.6 + 0.92 + 0.29 + 0.85) = 10,640 CPU-s. The
    follow-ups are 12,000 × rate = 2.0 / 3.07 / 0.97 / 2.83 CPU-h.
- **N6.** Done. 30 refusals in 4,000 on Sv stage 1 reach `over_limit`.

### Also checked

- `_calibration_key` matches labels longest-prefix-first, so `S_cont_*` is not read as `S`.
- The stage-2 refusals enter `over_limit` under their own key.

## Should-fix

### S1. `ready()` passes a confirmed calibration departure that has a note

**Evidence.**

- `ready()` adds `calibration_flags` to `needed`. It refuses only when a flagged row has no
  `DIAGNOSED` entry.
- `test_ready_refuses_until_every_pre_declaration_step_is_done` asserts that `ready()`
  passes with `calibration_flags=[("S","truth","iie")]` and the note "a learner defect, fixed".
- The declared exit in the `mediation_static` docstring (N2) allows only two outcomes:
  - a code defect is fixed and the pilots are re-run, after which the row is no longer
    flagged and its note is stale;
  - the learners change under a fresh declaration and pilot.

  Neither outcome leaves a confirmed calibration departure in the outcome at declaration time.
- So the note route has no legitimate use. It lets the declaration go ahead on a row that the
  pilot reads at more than 3.56 SD from 1. The run would almost surely read that row red with
  its interval excluding 1: a defect suspect, which "Red cells" says can never end as an owner
  row. The calibration R and rows would also describe the learner before the fix.

**Why should-fix and not blocker.** Reaching this state takes a note that the declared text
forbids. The gate's own test models exactly that note, though, so the path is not
hypothetical.

**Smallest fix.**

- In `ready()`, refuse any non-empty `outcome["calibration_flags"]` outright, with a message
  like "confirmed calibration departures: fix and re-run the pilots, or change the learners
  under a fresh pilot".
- Keep `needed` for `flagged` only, so a calibration key in `DIAGNOSED` counts as stale.
- Record the diagnosis in progress.md and the declaration commit message, not in
  `DIAGNOSED`.
- Change the test so that a flagged calibration row is refused even when it has a note.
- Update the `DIAGNOSED` comment and the docstring sentence "A confirmed departure needs a
  diagnosis recorded in DIAGNOSED".

This is a text change plus one branch. It needs no re-run.

### S2. The declared run reading drops two conditions of "Red cells"

**Evidence.**

- Under guide/studies.md "Red cells", a red row is a finite-sample red only when three things
  hold:
  - the 99% interval of its SE ratio contains 1;
  - its coverage is consistent with 0.95;
  - the diagnosis finds no defect.

  Every red cell is diagnosed first.
- The `mediation_static` docstring says "reads it by the guide's 'Red cells' unchanged". It
  then states only "red with its 99% interval containing 1 is a finite-sample red, published
  under `reporting` with an owner row".
- The `sizing.SCREEN_PASS` comment says the same.
- "Declare this reading before the run" makes this text the declared reading. As written, it
  would let a red row with off coverage, or one whose diagnosis finds a defect, become an
  owner row.

**Smallest fix.** Use the full condition in both places:

> "a red row is a finite-sample red, published under `reporting` with an owner row, only when
> its 99% interval contains 1, its coverage is consistent with 0.95 and its diagnosis finds no
> defect; any other red row is a defect suspect".

This is text only.

## Nits

- **N1. Coverage has no follow-up zone.** A row whose coverage lies between its per-row and
  family-wise bands (0.0089 to 0.0123 at 4,000 draws) is cleared without a follow-up, while the
  SE ratio has one. Since the run reading needs coverage consistent with 0.95, either add the
  coverage zone to `followup_laws`, or state in the docstring that the zone is for the SE ratio
  only.
- **N2. The stage-2 bootstrap tag is not in the distinctness test.**
  `x5s-calpilot-bootstrap-16k` is a new seed root, and
  `test_the_seeds_are_fresh_and_the_streams_distinct` does not check it. It is pilot-only and
  clearly distinct, so this is optional.
- **N3. `followup_laws` ignores stage-2 rows of laws it does not name.** A follow-up run on a
  law that was not called for is silently ignored. Its refusals still count. `classify` could
  list such laws so the extra draws are visible. This is optional.

## Remediation (2026-11-29, commit 11e45e9, x5-design2 worktree fast-forwarded onto the branch)

| item | resolution | where |
| --- | --- | --- |
| S1 note admits a departure | Adopted. `ready()` refuses any non-empty `calibration_flags` outright, with "fix and re-run the pilots, or change the learners under a fresh pilot". `DIAGNOSED` covers flagged consistent rows only, so a calibration key in it is stale. The diagnosis is recorded in the declaration commit message. The test now asserts refusal even with a note, and that the calibration note is then stale. The comment and docstring are updated | `mediation_static_pilot.ready`, `mediation_static.DIAGNOSED` and docstring, `test_ready_refuses_until_every_pre_declaration_step_is_done` |
| S2 Red-cells condition | Adopted, using your sentence in both places: finite-sample red only when the 99% SE-ratio interval contains 1, coverage is consistent with 0.95 and the diagnosis finds no defect; any other red row is a defect suspect | `mediation_static` docstring, `sizing.SCREEN_PASS` comment |
| N1 coverage zone | Adopted. `followup_laws` also calls a law whose row's coverage lies between its per-row and family-wise bands (0.0089 to 0.0123 at 4,000). Tested at 0.94 (follow-up) and 0.935 (confirmed). The pass simulation is unchanged, since coverage is held at 0.95 there | `sizing.followup_laws`, `test_the_two_stage_rule_...` |
| N2 16k bootstrap tag | Adopted. The seed test asserts that the three bootstrap roots give distinct seeds | `test_the_seeds_are_fresh_and_the_streams_distinct` |
| N3 uncalled follow-up | Adopted. `classify` warns on stage-2 draws for a law the rule did not call for. They are ignored, and their refusals still count. Tested | `_calibration_outcome`, `test_the_follow_up_is_owed_complete_and_read_on_its_pooled_draws` |

Checks: design test and gate modules: 1,482 passed, 3 skipped. The engine pilot's tree was not touched.
