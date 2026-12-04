# Review: plan-bootstrap-rerun.md rev 1 (plan review + study-design review)

2026-12-03. Read against cleverly-tmle origin/main 325bad182e and
`origin/claude/x131-bootstrap-screen` 8a592f579d. Files read: the plan,
`tests/studies/continuous_survival_underflow_rerun.py` (+ `.json` record),
`continuous_survival_bootstrap.py`, `continuous_survival_bootstrap_screen.py`, the screen's
`fits.csv`, `flagged-refits.csv` and `merge.json`, `tests/unit/test_underflow_rerun.py`,
`tests/unit/test_method_evidence.py` (composite branch), `src/cleverly/survival/engine.py`
(`_fit_data`, `_bootstrap`, `_replicate_budget`), `docs/development/testing-strategy.md`
"Targeted reruns" and `method-benchmarking.md` "Targeted regeneration record".

## What checks out

- **Counts.** From the screen's `fits.csv`: 52 fits with `underflow_refits > 0`; 50 kept
  (32 b1, 18 b2) and 2 withheld (b1:2894, b2:543). The withheld set is exactly the four known
  fits. So `BOOTSTRAP_KEYS` = 52 keys (33 b1, 19 b2) is the right set for the underflow change.
- **Completeness for the change itself.** The old refusal was raised in the initial pass, and the
  screen runs every refit's initial pass (`_screened` stubs `_target`), so every refit the old
  refusal took is in `flagged-refits.csv`. A refit that fitted under the old code had no deep pair,
  so #986's bit-for-bit argument covers it. A refit refused earlier for another reason is still
  refused for that reason. No fit with zero underflow refits can move under #986.
- **Point fit independent of refits.** `_fit_data` builds the whole result and only then calls
  `self._bootstrap(result, initial, seed)` (engine.py ~1028). `attach_bootstrap` adds intervals
  and a status, and no refit feeds `psi`. The claim holds.
- **Gated row columns.** `REPLICATE_COLUMNS` (schema.py). Of these, the bootstrap moves only
  `std_error`, `ci_lower`, `ci_upper` and `covered` (`result_rows`: percentile limits and
  bootstrap SE). `estimate`, `inference_estimate`, `initial_estimate`, `truth` and `n` are
  point-fit values. The claim holds for `replicates.parquet` (but see finding 4 for the other
  committed tables).
- **Cost arithmetic.** 32×500 + 18×1,400 + 3,800 ≈ 45,000 s, matching the #986 record (549 s and
  1,393 s per key).

## Findings

### 1. (blocker) The code path changed after every producer the record rests on

The record's rows were produced at f43bf6af (declared run), 04f068f2 (#986 rerun) and fc869eb7d
(screen). main now also has, in the fit path:

- #992 (325bad182e): new Cox information, compensated sums, and a whole-step rule
  ("a small Newton step whose predicted gain is below 1e-13|ℓ| is taken whole rather than
  halved... halving there crawled to the iteration cap at about a thousand events"). These studies
  fit `cox.default_library()` at n = 1,000, so this applies to them. A fit that used to crawl now
  ends elsewhere. With `½ δᵀIδ ≈ 1e-13|ℓ|`, |ℓ| ~ 5e3 and λ ~ 1e2, the coefficient gap is
  δ ~ 3e-6, far above the 1e-9 replay tolerance.
- de2581492f (X6 a2): risk Wald intervals now use a t at the curve's df. `estimate.ci` changes, and
  with it the rows' `wald_*` columns. `REPLICATE_COLUMNS` are unaffected.
- b113773a01 / c9e6636d4e: hazard learners are now cloned through their constructor.

None of these merges regenerated or declared anything for the bootstrap records
(`git show --stat 325bad182e` touches no `tests/canonical`). The plan never mentions the
"unchanged path" and "runtime" conditions of testing-strategy "Targeted reruns", and those
conditions are exactly what is at stake here. If #992 moves these fits, the 4,148 inherited fits
no longer match main either. A targeted rerun of 50 keys would then be the wrong instrument
("Use a complete rerun when the audit cannot bound the change"), and the question belongs to
X139, not this row.

**Fix.** Declare a pre-run drift gate, and run it before the 12.5 CPU-h leg:

- At the run HEAD, refit #986's two witnesses (b1:2893, b2:542) and its two replacements
  (b1:2894, b2:543). Their rows are in the record from 04f068f2, with the post-#986 engine.
- Require them to match within 1e-9 on `REPLICATE_COLUMNS`, with exact `failed_refits` and
  `jump_bounded_refits`. Exclude `wald_*`, which are expected to move.
- Declared rule: any miss stops the row and goes back to the owner with an X139 question. It is
  not tuned around.
- Queue the plan's four new witnesses first as well.

Refit b1:2894 and b2:543 rather than reusing their 04f068f2 rows (finding 5), so that all 52 keys
have one producer.

### 2. (blocker) analyse and install do not take kept fits; the plan says they "already loop"

Every place that assumes the two withheld keys or their kind:

- `BOOTSTRAP_KEYS` constant, the comment on `BOOTSTRAP` ("whose withheld fits b1 2894 and b2 543
  lost only underflow refits"), the module docstring and `REASONS` (B1/B2 suffix).
- `analyse`: the loop calls `_primary(slug, [result])` once per key and assigns `report[slug]`
  each time. With 33 keys only the last one survives, and each verdict is recomputed with one key
  spliced in. `report[slug]["failed_refits"]` is one scalar per study.
- `_primary`: `assert mine.empty, "a replaced key already has committed rows"` and
  `assert same.sum() == 1, "a replaced key is not one recorded failure"`. Both fail for every
  kept fit.
- `_rebuild_primary`: raises `"{cell}/{replicate} is not one recorded failure"` for a kept key.
  It also concatenates `committed` and `new` without dropping the committed rows of the key,
  which would duplicate 12 or 18 rows per fit. It needs a replace path like `_rebuild_reported`.
- `_extra` / `merge_readings`: adds `fits` and takes fit-weighted means. For kept fits that double
  counts: b1 `targeting-readings.csv` would go from 3,199 to 3,231 fits. It also folds in the new
  `mean_seconds`. `mean_jump_bounded_refits` and `fits_with_jump_bounded_refits` depend on the
  refits, and no artifact holds the old per-fit count to subtract.
  - Exact fix: capture per-refit `bounded` from `_drawn_replicate` (finding 3b). Then the old
    count is the new count minus the bounded flags on the flagged refits.
  - `mean_seconds`: either keep the baseline's per-fit seconds or declare that it moves.
- `build_install_plan`: raises `"the committed manifest is not the baseline's"` on a composite.
  Main's six records are composites now, so all six must first be restored with
  `git checkout BASELINE -- <six records>` (the path `_clean_head` allows). Step 6 omits this.
  - The new record digest re-stamps all six composites' `operation_plan` and `record`, including
    the four non-bootstrap studies whose rows do not change. Say so in the PR.
  - `baseline_key_rows` becomes nonzero (384 b1, 324 b2). Nothing checks it, but the plan should
    state it.
- `record["environment"]` is the one producer. `install` writes it into every composite, and
  `validate_composite_manifest` checks it. A leg at a new HEAD needs a per-section producer
  (method-benchmarking: "replacement fits: source commit, clean-state flag, result-determining
  module hashes, runtime"), and both functions must read it.
  - `test_underflow_rerun.py::_silent_producer` does `producer.pop("worktree_note")`, which
    raises `KeyError`, not `ValueError`, once a producer is clean.
- `CARRIED_TABLES`: the tuple generalises, but its meaning changes (finding 4).

These already generalise: `replacements()`, `key_mask`, `carried_digest`, the keys equality in
`validate_composite_manifest`, and the per-key bit check in `test_method_evidence.py`.
`test_continuous_survival_bootstrap_design.py::test_a_lost_fit_counts_against_the_bound_only`
pins one b1 failure, which stays true since b1:27 stays withheld.

### 3. Controls: two can pass when wrong, and one can fail when right

a. **Refit accounting vs `other_refusals` can fail for a correct replacement.**
   - The screen stops each refit at `_target`, so `other_refusals` leaves out every refusal from
     targeting onward. Such refusals were already in the committed fits and are unchanged.
   - A flagged refit now runs past the initial pass. It may meet the narrowed refusal (received
     arm, own time) or a targeting refusal. That is a true current-code result.
   - Under default memory settings `_replicate_budget` reads memory available now, and with 15
     concurrent processes "a replicate [can] refuse, and the bootstrap counts it as a failed
     refit".

   All 50 kept fits have `other_refusals = 0` and 1 to 5 underflow refits (not "1 to 7"; 7 was
   b2:543).

   **Fix.** Compare refusals refit by refit (3b), with declared dispositions:
   - no old-refusal message may appear;
   - a memory refusal reruns that key alone;
   - a flagged refit refused by a current rule is installed and reported;
   - a refusal at a non-flagged refit is a pre-existing targeting refusal;
   - a fit that crosses 5 failures (`WITHHELD_ABOVE`) would turn kept into failed. Install has no
     path for that, so stop and replan.

b. **Index identity, as written, cannot fail.** "The leg re-derives them" uses the same
   `_replicate_index` and design the screen used, outside the fit. It cannot detect a fit that
   drew other resamples.

   **Fix.** Wrap `engine._drawn_replicate` as a pass-through inside the real fit. Record each
   refit's index sha256, seed, reason and `bounded`, and compare all 500 against the screen's
   per-fit JSONs on `claude/x131-bootstrap-screen-ckpt` (at least the flagged ones). Check that
   the wrapper changes nothing: the witnesses replay with it on.

c. **Point estimate unchanged.** This is right, and it is a real control, since it fails under
   drift (finding 1).
   - Extend it to `inference_estimate`, `initial_estimate`, `truth` and `n`.
   - Fix the reason: an original-sample deep pair under the old code refused the whole fit (a
     recorded failure), not a withheld bootstrap.

d. **Witness replay "on every gated column".** The existing `_replay_misses` compares only
   `VALUES = ["estimate", "std_error"]`. Widen it to `ci_lower`, `ci_upper` (1e-9) and `covered`
   (exact). Name `wald_*` as excluded (finding 1).

### 4. Other committed tables move; the plan says only std_error, ci and covered do

- `targeting-readings.csv` (analysis-owned and hashed) moves through the jump-bounded counts and
  `mean_seconds` (finding 2).
- `calibration.csv`, `early-time.csv` and `paired-wald.csv` (B1) and `calibration.csv` (B2) read
  the bootstrap SE and the percentile and BCa limits of every fit, so 50 fits' readings in them
  are now stale, not merely missing.

The "analysis" condition says to recompute all affected bootstrap intervals. That cannot be done
here, because the other fits' per-fit readings are not committed. It is still acceptable, since
none carries a verdict, but it has to be declared as a deviation. The manifest attribution and
`REASONS` must say the tables read the declared run's bootstraps for those 50 fits. The
method-evidence page's "keep the declared run's 3,198 fits" must change to match.

### 5. Runner design

- `merge-bootstrap` "checks every key is present once at one HEAD". That contradicts reusing
  b1:2894 and b2:543 from 04f068f2 (numpy 2.5.5 there vs 2.5.4 in the screen). Refit them, for
  1,942 s more (finding 1).
- Order the queue longest-first (b2 keys and witnesses first). The drift gate goes before
  everything.
- Write each key as `.part` and then replace, as `run_shard` does. "Exists and parses" does not
  cover a truncated CSV.
- The resume key should hold HEAD and versions, as `_resume_key` does. Record per-key seconds and
  peak RSS.
- Threads: the refusal on OMP/MKL ≠ 1 is right. Since engine `n_jobs=1`, `_bootstrap_workers()`
  is 1 and #992's threaded nuisance fits stay serial.
- Wall time: the declared run's `mean_seconds` is 1,915 s per b1 fit, against 549 s in #986.
  Contention can triple per-fit time, so plan 2 to 3 h at `--jobs 15` rather than one hour, with
  memory headroom (3a).

### 6. Smaller corrections and gaps

- Step 1:
  - The screen module is already on main, identical to fc869eb7d
    (`git diff fc869eb7d2 origin/main -- …screen.py` is empty). Only the results directory is
    new.
  - `tests/tiers.py` lists `tests/unit` modules, not study modules. If the key test goes in
    `test_underflow_rerun.py` (already `ONCE`), no tier change is needed. A new unit module would
    need one.
  - `tests/docs_map.py` `IN_SCOPE` excludes study code ("Study code is out of scope").
  - Drop these clauses.
- Gates: B1 has no "ship rule" (that belongs to the variance study). The gated outputs are
  `performance-tests.csv` after failure accounting, plus `summary.csv`.
- Docs to update:
  - `docs/technical-reference/continuous-time-survival.md` ("Survivals that underflow",
    ~l.194-198);
  - `method-evidence/continuous-survival-bootstrap.md` ("replaced only the withheld fit",
    "3,198 fits", "complete for withheld fits only");
  - `method-evidence/continuous-survival-bootstrap-cross-fitted.md` (same);
  - the rerun module docstring ("The record of the run at 04f068f2…").
- Q1 scope: state that `continuous_survival_bootstrap_pilot.csv.gz` (200-refit pilot fits, also
  exposed to the old refusal) is out of scope. It is a declaration-time input that only
  `regenerate.pilot_refusals` reads, not validation evidence.
- `provenance-revisions.md`: not expected. The composite keeps the historical module hashes
  (`HISTORICAL`). The new producer's module hashes go in the record (finding 2).

## Verdict

NOT READY. Rev 2 needs:

1. A declared pre-run drift gate for #992, the X6 t-interval change and the learner-copy changes,
   with a stop rule.
2. A replace-kept-rows path through `analyse`, `_rebuild_primary` and the readings, plus the
   baseline-restore step, per-section producers and the test fix.
3. Per-refit capture inside the fit, so that index identity and refit accounting can fail, with
   declared dispositions for new refusals and kept→withheld.
4. Honest attribution of the carried tables and the targeting readings.
5. Runner fixes: one producer for all 52 keys, longest-first order, atomic checkpoints and a
   2-3 h estimate.
6. The step 1, gates and docs corrections.

## Re-review (rev 2)

2026-12-04. I read rev 2 (82960d75), the progress entries 4bb6179f and 454df35e, and the X139 fix
on cleverly-tmle `claude/x139-held-retry` d5329fd74b (#996). main is now 21c4022582 and does not
yet contain #996.

### The six findings

1. **Drift gate.** Answered. The probe was declared, it ran, and its outcome is recorded. The
   stall rule that came out of it is not workable; see the Step 0 section below.
2. **analyse and install.** Answered: per-study accumulation, a replace path that requires exactly
   12 or 18 rows, the baseline restore, per-section producers, and the side effects stated. One
   gap remains. With `.pop("worktree_note", None)`, `_silent_producer` does nothing to a clean
   producer. The gate then passes, so `pytest.raises(ValueError)` fails. Change the mutation to
   set `cleverly_worktree_clean` to False with no note, on each section's producer.
3. **Controls.** Answered, with one small gap. Index identity compares only the seeds across all
   500 refits. The per-fit JSONs hold `index_sha256` for every refit, so compare that as well. A
   matching seed alone shows nothing about the resample.
4. **Carried tables.** Answered. One assumption needs stating. The exact jump-bounded correction
   (new count minus the flagged refits' `bounded`) assumes that every non-flagged refit is
   unchanged between the old code and main. The stall below breaks that for some refits. Either
   state the assumption next to the correction, or carry those two columns as `mean_seconds` is
   carried.
5. **Runner.** Answered: one producer for all 52 keys, the queue order, `.part` writes, a resume
   key with thread counts, RSS, and the 43,000 + 7,600 s estimate at `--jobs 14`. Add one check:
   `run.json` refuses a HEAD that does not contain #996 (`git merge-base --is-ancestor`), since
   the plan runs only after #996 merges.
6. **Step 1, gates and docs.** Answered.

### Step 0's stall rule

The rule accepts a move on b1:2894 and b2:543 "only where every moved refit is a walk the old code
stalled (captured `steps` = 0 with halvings at the cap, at 04f068f2)". The run cannot evaluate it:

- The leg runs at main. The wrapper captures seed, index hash, reason and `bounded`. It captures
  no per-refit values, steps or halvings, at either commit.
- "At 04f068f2" needs a second, instrumented run of each replacement on the old tree.
- Only b1:2894's moves were attributed refit by refit, in uncommitted scratchpad scripts.
  b2:543's movement (SE 2e-4 to 3e-3) was never traced to stalled walks.

The rule also guards nothing. b1:2894 and b2:543 are keys: their 04f068f2 rows are replaced by
main's values whatever the comparison shows.

**Adopt the simpler form.** The witnesses are the drift gate: b1:2893 and b2:542 against the
record, and the four new witnesses against the committed rows, at 1e-9 with exact counts. Any
witness miss stops the run. Refit b1:2894 and b2:543 and replace them regardless. Record their
comparison with the 04f068f2 rows as information, citing X139's trace.

**What the simple form must not hide.** X139's trace shows the 5 moved refits of b1:2894 had no
underflow. The held-retry stall needed only a floor pair an ulp low, so the old code could have
stalled in a refit of any fit:

- the declared run at f43bf6af;
- the 4,148 inherited fits.

On those refits, main gives other values. Point fits look unaffected, since B1's
`converged_share` is 1.0, but stalled refits do not show in any committed artifact.

#996's equivalence slices compare #996 with main, so they say nothing about old code against
main. The two witnesses passing is two fits out of 4,148 ("a replay witness... does not establish
that every inherited fit is unchanged"). This rerun is still correct for its own claim: the
records match their code for every fit #986 moved. But it cannot claim the records match main.

- `REASONS`, the PR and the method-evidence pages must say the inherited bootstraps were produced
  by code whose held retry could stall at the initial fit, and that how often this happened is
  not measured.
- How often is an X139 question, not a blocker for this row. A declared sample replay of
  inherited fits, or a full regeneration, is X139's decision.
- Send that question to X139 now, so it is not lost.

### Verdict

READY WITH FIXES:

1. Replace Step 0's stall-acceptance rule with the simple form: the witnesses are the gate, and
   the two replacements are refit and replaced regardless, with their comparison recorded as
   information.
2. State the inherited stall exposure in `REASONS`, the PR and the docs, and raise it with X139.
   Also state the jump-bounded correction's dependence on unchanged non-flagged refits, or carry
   those columns.
3. Fix the `_silent_producer` mutation so it still makes the gate refuse a clean producer.
4. Compare `index_sha256` for all 500 refits, not only the seeds.
5. `run.json` refuses a HEAD that does not contain #996.
