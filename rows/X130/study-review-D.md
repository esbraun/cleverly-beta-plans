# X130 Part D: study design and implementation review of `learner-assessment-families`

Reviewed: esbraun/cleverly-tmle `claude/project-thread-vt4nh2-d` at `49f6199a4e`, the study commits
`2fef321cf3`, `e7f84cf3b5` and `49f6199a4e`. Files:

- `tests/studies/learner_assessment_families.py`
- `tests/studies/learner_assessment_families_properties.py`
- `tests/studies/_learner_assessment_families_{laws,cells,rules}.py`
- `tests/canonical/learner_assessment_families/regenerate.py`
- `tests/unit/test_learner_assessment_families_design.py`

The reference is plan-D rev D3, section 5. The review was read-only, at Opus medium. Tests run:
`pytest -n 4 tests/unit/test_learner_assessment_families_design.py tests/unit/test_test_tiers.py`,
43 passed. A direct call of `budget()` gave the figures in "Cost" below.

**Verdict.** The screen can run now, and the pilot can run once the M1 fix lands. M1 is a small,
local fix: the exact-scaling gates G4' and G9' compare a value with itself, so they cannot fail.
The pilot's stop rules do not read G4' or G9', so the pilot could run first if the fix is landed
before the declaration. Landing the fix first is better because the pilot's ladder keys then run
the fixed cell. The minors can follow in the same change or before the declared run. None of them
blocks the screen.

## Major

### S-M1. G4' and G9' compare the cell's own recomputation with itself, so they cannot fail

**Where.** `ladder_sample` (`_learner_assessment_families_cells.py:180-215`) and `scaled_exact`
(`learner_assessment_families_properties.py:94`).

**What the code does.** `ladder_sample` takes the values, `std_error`, `n` and `m` that the
wrapped `subset_reading` recorded. It then computes `rho` twice through the same function: once at
`std_error` (the stored `"rho"`, called `honest`) and once at `0.8 * std_error` (`"scaled_rho"`).
`scaled_exact` checks that the second is the first divided by 0.8.

**Why that reads nothing.** The rho of `subset_reading` is the subset spread over a reference
proportional to the SE (`subset_reference_sd`). So the identity holds for any recorded values and
any recorded SE, whether or not the SE was wired correctly. A wrong `std_error` passes, and so
does a shipped rung `rho` that is not the one recomputed. The design test's witness
(`test_the_scaled_rule_fails_when_the_arithmetic_moves`) changes `scaled_rho` in synthetic rows,
which the real cell can never produce. G4' is gated on every run, and G9' whenever a candidate is
screened, so two positive cells are always green.

**This departs from Parts B and C.** In `_learner_assessment_dose_cells.py:256-262` and
`_learner_assessment_cells.py:109-111`, the scaled reading is computed from the fit's own SE,
`result.estimates[name].std_error`, read independently of the tool. It is then compared with the
*shipped* rung's `rho` from the tool's output.

**Fix.** In `ladder_sample`, recompute `honest` and `scaled` at `float(result[estimand].plugin_std_error)`,
taken from the fit and not from the recorded options. Make `scaled_exact` require both of these:

- the shipped `rung["rho"]` (the tool's `rho at 0.7`) equals `honest` to rounding;
- `scaled` equals `honest / 0.8`.

Optionally, also assert that `last["std_error"]` equals the fit's plugin SE, and that exactly one
reading was recorded for the estimand. `recorded[-1]` silently takes the last one.

Add a witness that runs the real cell on a tiny fit with the recorded SE perturbed. For example,
patch the recording wrapper to pass `1.1 * std_error` to the shipped reading. The witness then
checks that the G4' flag becomes true. That witness is the "deliberate-mutation control" for a
term that vanishes at the truth, as CLAUDE.md requires.

## Minor

### S-m1. The reported 55 CPU-h appears to leave out the screened candidate's C-S3 ladder

At the plan's rates, `budget()` gives 69.4 CPU-h for the declared run without a candidate and
104.4 with one. The candidate adds its ladder, 200 × 121 × 5 s = 33.6 h, and its `R = 1000`
entry, 1.4 h. The pilot is 12.9 h without a candidate and 19.6 h with one. The screen is 0.83 h.

The measured figures match the no-candidate run once two known savings are applied:

- **Ladder refits at 0.7 n.** Each refit costs about 0.7 of a full fit, but `key_seconds`
  charges the ladder `(1 + 120)` full fits.
- **Drift stops early.** Deviation 9: up to 40 refits per share, 80 at most, and fewer when the
  interval is narrow enough.

| run | plan budget, no candidate | after both savings | measured |
| --- | --- | --- | --- |
| declared | 69.4 h | about 54 h | 55 h |
| pilot | 12.9 h | about 10.7 h | 10 h |

With the candidate included, the savings would bring 104 h down to about 77 h, which does not
match 55.

The code is right: `declared_counts()` and `counts_of(PILOT)` add the candidate once
`SCREEN_RECORD` is set. But the measured figures were evidently taken while the record was empty,
for example from a smoke. The screen's measured 0.4 h over 600 fits is about 2.4 s a fit on
average. Adding the candidate at 0.7 × 121 refits gives:

- **Declared run:** about 66 h at the average rate, or up to about 80 h if candidate (iii) is the
  slow one at about 5 s.
- **Pilot:** about 12–14 h.

Both are inside the plan's 105 ± 50 band. So the gap is accounted for, and no work is missing
from the counts.

**Action:** after the screen fills `SCREEN_RECORD`, restate the cost and the shard placement from
`pilot_verdicts()["declared_cpu_hours"]`, which includes the candidate. The C-S3 block was the
plan's reason to split C-S3 across two of five shards.

### S-m2. A control passes at any rate below the 172 floor

The K gates read `not separation(valid, control)` (`learner_assessment_families_properties.py:589`).
That matches the plan's wording, "gated to fail G2", and Part B's precedent. But a control flagging
100 of 200 still "fails as required". In the declared run, the gate can show a wiring failure only
when the control detects outright.

The real check is the pilot's stop at more than 5 of 40, and the plan does declare that. The
declared rows should print each control's rate with its interval next to the verdict. `rules` in
`printed.csv` carries the counts, so this is about the docs' reading: the docs should quote the
rate and not "fails G2".

No change to the gate is needed, since moving it now would change a declared rule.

### S-m3. G9's cell is marked `positive` even when the entry later fails

`role_of` gates G9 on the pilot's probability alone (`gated("G9", record)`). `verdicts` then
ungates G9 when the entry is not confirmed (`:619`). So a cell can carry the `positive` role with
no verdict written: it stays `passed=True` by default.

**Fix:** either write the entry into `role_of` (it is not known when rows are built, so the
simpler fix is the next option), or have `summarize_properties` set a gated-off positive cell to
`diagnostic`. Otherwise the summary shows a green "positive" G9 that was never judged.

### S-m4. The P-ok-CS ladder rate is quoted beside a registered figure from a 10-fold study

Deviation 8, five folds, is the plan's own law CS ("n = 1000 with five folds"), so it is not a
deviation from plan D. But C-S3's printed P-ok-CS rate is to be quoted "beside the registered 0.080
to 0.095", which came from the registered CS study at 10 folds. The docs must name the fold
difference when they put the two side by side, or quote them separately.

### S-m5. Plans references in a committed artifact

The `PRINTED` item `"C-M1: P-hdrop's detection at n = 1000 (implementation review D2)"` is written
into `printed.csv`, which is a published study artifact. The module docstrings also cite
"plan-D rev D3 … plans repository" and "review D2".

The docstrings follow the precedent of the Part B and C study modules, and `tests/` is not public
docs. The printed item label is the one place a plans-review name reaches a published file.
Reword it to "(the n = 1000 line)".

## Plan section 5, item by item

- **Laws.** The laws match 5.1 and 5.2: S at `n = 2000` (`mediation_law.N`), CS at 1000 with five
  folds and `t = 1.12`, and L1 at 1000. The truths and true mechanisms are pinned by the design test.
  Pipelines match 5.2. Candidates (ii) and (iii) are exactly as the plan states them.
- **Controls can show their failure.** Each own-input basis drops exactly what the reduced pipeline
  drops:
  - K1 is `h`'s window without `M1`. The window widths are distinct (3, 4, 5, 6), and the width-5
    selection is pinned by `test_the_mediation_windows_and_the_k1_basis`.
  - K3 is `(X1, X2)`.
  - K5 is `W` without `W1`.
  - K5' is the reduced design's own pairwise interactions.

  A wiring error that leaks the dropped input into the basis would make the control detect, and
  the gate would go red. The pilot's 5 of 40 stop is the sharper check (S-m2). G4'/G9' cannot show
  a failure (S-M1).
- **Cell sizes and replications.** The counts match 5.3 and 5.4:
  - history and history_small 200;
  - oracles 1000;
  - ladders 200 at 120 refits on the 0.7 rung (`LADDER_DRAWS = 120`);
  - drift 50;
  - direct `R = 1000`;
  - pilot 40 and 400, with direct `R = 200`;
  - screen `R = 200`.

  The family product uses the plan's items: 0.9972³ × 0.999³ × 0.999³ × 0.99² = 0.966, or 0.952
  on the probe predictives. The pilot stops below 0.95. The K items, at about 1, are left out
  correctly. The 0.952 margin is thin, and the plan's declared response is larger counts, never a
  moved cap.
- **Gates read what they claim.**
  - G1/G5/G8 read the unadjusted target count against [31, 71].
  - G2/G6/G10 read the Bonferroni target flag with Part B's `detects`, against M2's comparison. The
    comparison is recomputed at `R = 1000`, as 5.4 says.
  - G3a/G7a/G11a read the family flag against the pilot cap, which is `None` above 100 and then
    printed.
  - G4/G9 read upward counts with `separates`, gated at a predictive probability of at least 0.99.
  - G9's entry uses the chi-square lower bound on the SD at `R = 1000`.
  - Argument order is consistent between `jeffreys_pass_probability`, `detection_pass_probability`
    and the family table.
  - The exception is G4'/G9' (S-M1).
- **Every declared gate is read by code.** `rule_cells` and `verdicts` cover G1–G11a, G4', G9', K1–K6
  and K5'. Each gated rule writes its cell, and `PROPERTY_RULES` makes every gated row unaccountable
  at `FAILURE_BOUND = 0`. The primary phase keeps the record's 0.01. The printed items match 5.3
  one for one, as the design test asserts.
- **Seeds.** Every seed is a blake2b hash of (stream, labels) under `SeedSequence(SEED)`, kept off
  the probes' range and floor. Streams are distinct per stage (screen, pilot, smoke) and per kind in
  the declared run (cells, oracle, direct). Data seeds are shared across one pipeline's kinds, as
  in Part C, and independent across pipelines, which matches the independent-interval comparison.
- **Crash safety, sharding and resume.**
  - Every key is checkpointed by `fit_properties`.
  - The stage stamps are written atomically (tmp + replace) and carry a resume key: commit, tree,
    versions, scale, and for the pilot the candidate. A directory holding another key or another
    stage is refused.
  - Shards are contiguous blocks of every cell (`index * k // count`).
  - The merge refuses incomplete, overlapping, mixed-split or missing shards, and missing
    checkpoints. It then reads the values back without fitting.
  - The declared run reuses `ShardedRun`, which earlier studies already use.
  - The design test covers shard cover, resume and the merge refusals.

## The reported deviations

1. **P-se-CS (i) uses `StratifiedNelsonAalen(by=(0,1))` alone, in sample.** Accepted. The engine
   refuses to mix it with Cox (roadmap X6), and a candidate only has to be SE-short. Any bias from
   a stratified-only hazard does not enter the SE ratio or `rho`. If (i) is not SE-short, the screen
   drops it. The `R = 1000` entry guards against the winner's curse. Record the change in the
   pipeline description, which `LABELS` already does.
2. **(ii) 1-NN propensity, (iii) interaction Cox with a 3-NN propensity.** These are exactly plan
   5.2, so they are not deviations.
3. **A screen stage (`R = 200` of each candidate) that fills `SCREEN_RECORD` before the pilot.**
   Accepted. It is the plan's "C-S3 screen" row of 5.4 run first, so the pilot's C-S3 rung knows
   its candidate. Its seeds are on a stream of its own.
4. **Ladder patched to `(0.7,)`, with `subset_reading` wrapped.** The single rung is the plan's
   "0.7 rung". The patch takes effect because the ladder imports both names inside the function
   at call time (`_learner_families.py:991-992`), and it is undone (design test). The wrapper's
   use for G4'/G9' is S-M1.
5. **P-ok-M's nuisance-error baseline from its C-M1 fits.** Accepted. It is the same pipeline, law
   and `n`, with 200 data sets. P-ok-M's direct simulation is the primary phase, which carries no
   errors. The docstring of `mean_error` says so.
6. **G9's entry recorded in `printed.csv`.** Accepted. In `printed.csv` it is the `entry` field of
   G9's verdict and the `c_s3_g9_entry` column. The plan says the decision is recorded "in the
   run's manifest", and `printed.csv` is a published property artifact beside it.

   The plan also says the entry is read "before any C-S3 row". Here the decision is a mechanical
   function of the direct rows, so no person reads a C-S3 row first, and the order cannot bias
   it. See S-m3 for the role it leaves.
7. **Law S kept at `n = 2000`, plus an ungated P-hdrop line at `n = 1000` on 200 data sets.** This
   is the recommendation of implementation review D2 (h witness at 45/60 at `n = 1000`). It is
   printed, never gated.
8. **CS with 5 folds against the registered study's 10.** This is plan 5.1's law CS. See S-m4 on
   quoting it beside the registered rate.
9. **A P-ok-M drift key with 40 refits, not 80.** Expected. The drift check starts at 5 draws per
   share and stops at the target width, with at most 40 per share. The budget's 80 is an upper
   bound, so this over-counts and does not under-count.

## Cost

The measured cost is about 55 CPU-h for the main run, 10 h for the pilot and 0.4 h for the screen.
The plan has 105 h for the main run and 20.5 h for the pilot and screen. Three things explain the
gap: refits on 0.7 n rows, drift stopping early, and, most likely, an empty `SCREEN_RECORD` when
the figures were taken (S-m1). With the candidate included, expect about 66–80 h for the declared
run and 12–14 h for the pilot. That is inside the plan's band. No declared work is missing from
`counts_of`.
