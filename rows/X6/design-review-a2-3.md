# Review 3: post-pilot declaration of continuous-survival-early-interval (X6 a2), commit 822375b7

**Verdict: run as declared, after two text-only fixes (M1, M2).** Neither fix changes a number,
the count or any reading, so neither moves the declaration. Both post-pilot changes are valid. The
harm-row change did not let the declaration pass where a coherent reading would have stopped it.
Under the reading that fits a power statement (each row's coverage held at or below the harm
boundary of 0.98), the count stays at 6,000. The 6,000 count and the declared constants check out.
The likely result is that the t does not ship. That result would be informative, not an artefact,
as long as the run publishes the clause intervals (m3).

Counts: **blocker 0, major 2, minor 4, nit 2.**

No repository file was changed. The scratch files are in `/tmp/claude-0/a2/review3/`:
- `rows.py`, `g.pkl`: per-row pilot coverages of the benefit family.
- `harm.py`: the harm-row readings below.

Note: during this review the worktree gained uncommitted sharding edits to `regenerate.py`,
`continuous_survival_early_interval.py`, `_readings.py`, `tiers.py` and two new files. They are not
part of 822375b7, and this review does not assess them. The design-test run below ran against that
worktree.

## What I checked

- `git diff f828fd2e..822375b7`, the pilot module, the readings module, `regenerate.py`, and plan-a2
  sections 4.2 to 4.6. I also read design review 2, M2 and nit 5.
- The ladder at `/tmp/claude-0/a2/sizing/ladder.csv` and both ladder logs. The old log had count 0,
  bound by "the rule's joint power 0.90". The new log has count 6,000.
- The per-row t and shipped coverages from the committed pilot, and the pilot's first-quartile
  D(shipped) − D(t).
- Four readings of the harm-row clause at counts from 2,000 to 8,000.
- Design test: `pytest -q -n 4 tests/unit/test_continuous_survival_early_interval_design.py` gave
  **30 passed, 4 skipped** (the skips wait for primary artifacts, plus the pre-pilot declaration
  test). It took 304 s.

## (a) The two post-pilot changes

### Change 1, `failure_refusals` reads the allowance at the count it checks: valid, not gaming

The old call `allowed(record, impl, cell)` read `record.replicates`, which was
`PRIMARY_REPLICATES = PENDING_REPLICATES = 0`. That gave an allowance of 0, so any cell with a
non-negligible predicted failure count was refused, whatever the pilot showed. The new call,
`allowance(bound, replicates)`, gives floor(0.01 × 6,000) = 60. The old code would give exactly the
same value now that `PRIMARY_REPLICATES = 6,000`. The change is therefore result-neutral at the
declared count and only removes a circular dependency. The pilot lost one fit (W2) in 4,000 gated
draws, so nothing is near the bound.

### Change 2, the harm-row clause read jointly at the pilot's coverages: valid in substance, but undeclared (M1)

The table compares the readings of P(no harm row fires) over the 72 benefit-family rows. The fire
threshold at 6,000 fits is an observed coverage of at least 0.9847 (5,908/6,000).

| reading | 2,000 | 4,000 | 6,000 | 8,000 |
| --- | --- | --- | --- | --- |
| plug-in at pilot coverages (product of binomials) | 0.994 | 0.995 | 0.995 | 0.995 |
| as declared: pseudo-runs, joint with the rule (ladder `harm_rows`) | 0.992 | 0.994 | 0.992 | 0.992 |
| **boundary: each row at min(90% upper, 0.98)** | — | — | **0.985** (5,600: 0.985) | 0.984 |
| posterior predictive (Jeffreys; independence across rows) | 0.891 | 0.791 | 0.708 | 0.645 |
| largest single-row fire probability, rows at their 90% upper bounds one at a time | 0.195 | 0.467 | 0.712 | 0.866 |
| old: union bound, all rows at their 90% upper bounds | 0.607 | 0.061 | 0 | 0 |

Three rows drive every pessimistic reading:

| row | t coverage | 90% upper bound | posterior-predictive P(fire) at 6,000 |
| --- | --- | --- | --- |
| W2 control cause 2 at 0.12 | 0.980 | 0.985 | 0.14 |
| W4 treated cause 1 at 0.63 | 0.979 | 0.985 | 0.10 |
| W2 control cause 2 at 0.36 | 0.978 | 0.984 | 0.07 |

Their 90% upper bounds lie **inside the harm region**. The posterior predictive, the
one-row-at-a-time upper reading and the union bound all fall as the count rises, and no count
rescues them. Each of these readings measures P(the clause detects a real harm | harm), which is
the harm clause doing its job, not a shortfall in the study's power to ship a good t. Under any of
them no count up to the cap reaches 0.90, so they cannot size a count. Read that way, the old
union bound did not "stop for lack of power": it stopped for the probability that the t is actually
harmful at some row.

The coherent conservative reading for a power statement places the alternative ("a t worth
shipping") at its least favourable point. That point is each row at the harm boundary of 0.98 at
most, and otherwise at its pilot upper bound. The reading gives 0.985 at 6,000. With Bonferroni,
`ships ≈ rule_joint − 0.015 = 0.9385 − 0.015 = 0.924`, which clears 0.90 by 2 Monte Carlo
standard errors (0.912). At 5,600 it gives 0.9165 − 0.015 = 0.902, which fails the 2-SE margin.
**The count is 6,000 under the boundary reading too.** The plug-in is not what let the declaration
pass. The union bound was a reading that could never pass, and design review 2 (M2) had already
called it "very conservative" before the pilot.

So the change is not gaming. Two problems remain:
- It contradicts the text the run declares (M1).
- Its justification ("at the pilot's coverages") is weaker than it needs to be (m1).

The honest pre-run figure is P(a harm row fires) ≈ 0.29 at 6,000 under the posterior predictive.
The declaration should state it (m2).

## (b) The count and the rest of the declaration

- **PRIMARY_REPLICATES = 6,000: correct.** `primary_rule_count` = 6,000 and `share_floor_count` =
  4,000. `ships` minus 2 Monte Carlo SE is 0.8956 at 5,600 and 0.920 at 6,000. Both the shared
  rule's floor and the joint power bind at 6,000 (n2). The count is robust: it stays at 6,000 even
  if the 5,600 rung drifted across 0.90, because the floor holds it there.
- **COMPARATOR_FACTOR = 1.04329**, **HARM_ROW** (W2 treated cause 1 at 0.77, shipped 0.9499, the
  nearest to 0.95) and **HARM_FACTOR = 1.4749** match `pilot.harm_control` and
  `comparator_factor`. `pilot_refusals` checks them to 1e-12.
- **Controls:** the harm control has power 1.000 and the coverage control 1.000 at 6,000. Void is
  about 4e-9.
- **FUNCTIONAL_POWER_OK = True:** `functionals_at_zero` = 1.0 at 6,000, and `functionals_excess`
  = 1.0 at the pilot's effect.
- `harm_later` passes with probability 1.0 at every count.
- The failure check is clean at 6,000 (change 1).

## (c) Should the 6,000-fit primary run?

**Yes.**
- The pilot's first-quartile gain is D(shipped) − D(t) = 4.0e-5, against the declared 1.3e-4. The
  detectable gain at 6,000 is 7.9e-5, and the power at the pilot's point is 0.26.
- With the harm rows (posterior predictive about 0.71), a rough pilot-informed probability that the
  t ships is about 0.2.
- The plan declared that the pilot gives the spread, not the gain. Re-sizing on the pilot's point,
  or abandoning the run on it, would be the post-hoc move.

The run is informative either way:
- At 6,000 the 99% half-width on the first-quartile gain is about 5.3e-5 (SD about 2.06e-5). If the
  truth is near 4e-5, the run excludes the selection fits' 1.3e-4. It also separates "the t is not
  better at the first quartile" from "it is worse".
- It still decides the functionals verdict, the share floor and the gated later rows.

**Do the clauses read what is intended on over-covering rows?** Yes.
- `benefit_shipped` is D, which penalises over-coverage symmetrically. At W2 control cause 2 at
  0.12 (shipped 0.964, t 0.980) the row adds −7e-4. At W2 treated cause 2 at 0.12 (shipped 0.917,
  t 0.952) it adds +1.1e-3. That is the declared claim: rows closer to 0.95 in squared deviation.
  The over-coverage comes from the switched SE at rows where the df is 25 to 40, where t/z is about
  1.03. The t inherits that over-coverage rather than causing it. A no-ship then means that the t's
  df does not target the rows that under-cover, which is a real finding.
- `harm_rows` fires only when the t's 99% lower bound exceeds 0.98 **and** the shipped interval's
  does not. A row where the normal interval already sits above 0.98 cannot blame the t. The
  pseudo-run version `_harm_row_fires` uses the same Clopper-Pearson lower bound as
  `readings.harm_rows` (`beta.ppf(0.005, k, R − k + 1)`).

There is no flaw that makes the run misleading. The one gap is that `ship-rule.csv` commits only
booleans, so a no-ship would not carry the interval that says why (m3).

## Findings

### Major

**M1. The post-pilot harm-row change is undeclared where the run's declaration lives.**
- **Where:** `regenerate.py` docstring and plan-a2 section 4.6.
  - The `regenerate.py` docstring lists "changes from plan-a2 rev 5, declared before any run". Its
    sizing bullet does not mention the harm-row term.
  - Plan-a2 4.6, item 6, still says the joint pass is read "less the harm-row union bound's
    shortfall". The plan states that 4.6 supersedes the earlier text and that each change is
    declared in `regenerate.py`.
  - Only the pilot module's docstring records the change.
- **Why major:** this is the one design change made after seeing pilot data. A reader of the
  record would find the sizing text contradicting the code that set the count.
- **Fix:**
  - Add a separate paragraph to `regenerate.py`, headed "Changes after the pilot, before any
    primary fit". It should give:
    - the old reading (union bound, 0 from 4,400, which stopped the declaration);
    - the new one (joint on the pseudo-runs, `ships` 0.931 at 6,000);
    - why the old reading measured P(detect | harm) rather than power;
    - the boundary reading (0.985, count unchanged at 6,000).
  - List the `failure_refusals` fix in the same paragraph.
  - Record both in plan-a2 as rev 7, item 10.
  - Neither edit is result-determining.

**M2. Stale control text in `regenerate.py`.**
- **Where:** the "Red-cell readings" paragraph still describes the coverage control as "the t at
  0.85 times the standard error". The declared value is 0.70 (`SHRUNKEN_SE_FACTOR`, and the
  change list a few lines below).
- **Why major:** the run's declaration states the control wrongly.
- **Fix:** change "0.85" to "0.70" there and check the whole docstring for other
  rev-5 figures.

### Minor

**m1. The harm-row term is justified by a plug-in when the boundary reading is the principled
one.**
- **Where:** `run_powers` and the pilot docstring.
- **What happens:** at the pilot's coverages, a row whose pilot t coverage is above 0.98 would lower
  `ships` as the count grows, and could stop a declaration for a reason that is not power. No row
  here is above 0.980, so the result does not change.
- **Fix:** either cap each row at 0.98 in the reading, for example by reporting
  `harm_rows_boundary = Π(1 − P_fire(min(upper90, 0.98)))` beside it, or at least state the
  boundary argument in the docstring and declaration. Both readings give 6,000.

**m2. The declaration does not state the pilot-informed outlook.**
- **Where:** the ladder reports the at-pilot powers. Nothing states P(a harm row fires) under the
  posterior predictive (about 0.29 at 6,000), or a ship probability at the pilot's own point (about
  0.2).
- **Fix:** write both into the declaration paragraph, so that a no-ship is read as expected and not
  as a surprise or an instrument fault. Use `harm.py` for the harm figure, and multiply the rule
  clauses at the pilot point by the harm figure for the ship figure.

**m3. A no-ship would be uninterpretable from the committed verdict file.**
- **Where:** `ship_rule` writes only `passed`. The value and the 99% low/high of each clause from
  `clause_readings` are not committed. They can be recomputed from `interval-rows.csv.gz`, but the
  published record would say only "benefit_shipped: False".
- **Fix:** before the run, add the `value`, `low` and `high` columns, or a `clause-readings.csv`,
  to the artifacts. This is result-neutral and lets the record say "first-quartile gain 4e-5
  (−1e-5, 9e-5), not shown" rather than just "failed".

**m4. No witness test for either post-pilot change.**
- **Where:** the design test.
- **Fix:** add two tests. Both are fast and on synthetic rows.
  - Harm rows: push one row's t coverage to 0.995 and require `_harm_row_fires` to equal 1 and to
    agree with `readings.harm_rows` on the same coverages. Also require it to be 0 when the shipped
    interval is above 0.98 as well. This is the deliberate-mutation control that CLAUDE.md asks for.
  - Failures: require `failure_refusals` to return nothing for 1 failure in 1,000 at 6,000, and to
    refuse for about 30 failures.

### Nit

**n1. `failure_refusals` duplicates the bound lookup from `allowed()`.**
- **Fix:** a one-line helper in `evidence.failures`, `allowed_at(record, impl, replicates)`, would
  keep the two in step. This is optional.

**n2. Both checks bind at 6,000, not only the floor.**
- **Where:** the declaration note says that the shared primary rule's floor binds at 6,000. The
  joint-power check also first passes there: 5,600 gives 0.8956 after the 2-SE margin.
- **Fix:** say that both bind, which also shows that the count is robust to Monte Carlo drift at
  the 5,600 rung.

---

# Round 2: commit 36db1524 (diff 822375b7..36db1524)

**Verdict: run as declared (sharded), with two record fixes outside the code (R2-M1), to make
before the shards start.** Nothing in the shard or merge code can publish a record that differs
from an unsharded run's at the same commit and key, or join shards from different commits or
keys. Counts: **blocker 0, major 1, minor 3, nit 3.**

## What I checked

- The diff, and `tests/canonical/primary_shards.py` line by line against the shard and merge code
  in `tests/canonical/continuous_time_longitudinal/regenerate.py`. The new file is that code
  generalised over the study module. The only change is that `SHARDS` is no longer fixed. The merge
  checks that the shards agree on k.
- The driver paths the merge depends on:
  - `regenerate.run_key` and `main`'s scratch path;
  - `_claim_scratch` and `_python_phase`;
  - `declared_run.run` and `declared`;
  - `replication.fit_replicates` (checkpoint naming, failure checkpointing, reuse);
  - `manifest.merged_shards`.
- Tests:
  `pytest -q -n 4 tests/unit/test_continuous_survival_early_interval_shards.py tests/unit/test_continuous_survival_early_interval_design.py -k "shard or merge or harm_row_reading or failure_check or ships_where"`
  gave **10 passed** in 88 s. These are the 4 shard tests, the 5 new witness tests (one of them
  parametrised four ways) and the ship-rule test, which covers the new clause columns.

## Can a merge publish something an unsharded run would not?

1. **Same rows.**
   - `shard_keys` splits each cell by `r % k`. Each key's seed is
     `replicate_seed(STUDY, cell, r)`, and its checkpoint name is `_ident(impl, "primary", cell,
     r)`. Neither depends on the shard.
   - `merge_refusals` requires the joined checkpoint set to equal
     `checkpoint_files(replicates, None)` exactly.
   - The merged run then calls the unsharded `draw_and_fit` under the same checkpoint root, so it
     reuses every key and fits none. The byte-identity test asserts "reusing 40 checkpointed
     replicates".
   - Failures are checkpointed as `(substitute, record)` pairs, so a failure record survives the
     join. The test's stand-in W2 failure covers this.
   - No sample spill is used, so the checkpoints hold no machine paths.
2. **Same scratch and key.**
   - `run_record` and `run_key` build the record as `regenerate.main` does: `replace(base,
     replicates, n, scenario_n=_declared_sizes(...))` with `reference_environment`. The merge
     claims `runs_root()/slug/digest(key)[:12]`, the scratch `main` will open.
   - `--fresh` is removed before `run`, so `_claim_scratch` does not delete the copied checkpoints.
   - If the two paths ever diverged, the run would refit everything. That would be slow and
     visible ("reusing N"), but it would not publish a wrong record.
3. **Same commit, tree and versions.**
   - Each shard writes `driver.digest(key)` into `shard.json`, and the merge refuses any shard whose
     digest differs from its own key. The key holds:
     - the declaration hash;
     - the git HEAD, the clean flag and the dirty-diff digest;
     - n, the per-scenario n and the replicates;
     - the versions of python, numpy, scipy, pandas and scikit-learn.
   - The merge also refuses mixed heads, a head other than its own, and smoke shards mixed with
     declared ones.
   - The guard (`refusals(False)`, a clean pushed tree) runs on every declared shard and on the
     merge, and the pilot guard `refuse_undeclared` runs before both.
   - A shard output written under another key is refused on resume unless `--fresh`.
4. **Coverage of the run.**
   - Gaps, overlaps, mixed k, incomplete shards and missing checkpoint files are each refused before
     anything is copied.
   - `complete` is computed from the checkpoint files, not from a counter.
5. **Manifest.** It is the unsharded manifest plus `generated_with.shards`, which records each
   shard's commit, runtime and machine. The test checks equality after removing that field.

The residual risks, all inherited from the longitudinal review and accepted there, are R2-m2 and
the nits.

## Findings

### Major

**R2-M1. The post-pilot declaration cites records that do not exist yet.**
- **Where:** `regenerate.py` says the changes after the pilot are recorded in "plan-a2 4.6" and in
  "post-pilot design review `rows/X6/design-review-a2-3.md`".
  - In `/home/user/cleverly-beta-plans` (HEAD cb1e411), plan-a2 4.6 item 6 still reads "less the
    harm-row union bound's shortfall", and there is no item for the two post-pilot changes.
  - `rows/X6/design-review-a2-3.md` does not exist; this review is still only at
    `/tmp/claude-0/a2/review3/review.md`.
- **Why major:** this is the remaining half of round 1's M1. The run's declaration points to a plan
  that contradicts it and to a review that is not there.
- **Fix:** before the shards start, three changes, none of them in the code:
  - add plan-a2 rev 7, item 10, covering the failure-allowance fix, the harm-row reading with its
    numbers, and the outlook;
  - edit item 6;
  - copy this review to `rows/X6/design-review-a2-3.md`.

### Minor

**R2-m1. The failure witness does not tell the new code from the old.**
- **Where:** `test_the_failure_check_reads_the_allowance_at_its_count` checks at
  `study.PRIMARY_REPLICATES` = 6,000. That is now also the record's own count, so the old
  `allowed(record, …)` would give the same 60 and pass both asserts.
- **Fix:** also check at a count other than the record's. For example, 15 failures per 1,000 at
  2,000 must refuse every gated cell: the allowance there is 20 against an expected 30, while the
  record's allowance of 60 would let it through.

**R2-m2. Shards on different machines only warn.**
- **Where:** `merge_run`.
- **What happens:** the resume key holds no CPU or BLAS, nor the versions of narwhals or joblib.
  CPU and BLAS go into `shard.json` and the manifest's `shards` entries. A mixed-CPU merge only
  prints a warning, and its rows need not equal an unsharded run's on one machine. This was
  accepted for the longitudinal record (its review SH1), and the record stays a valid realisation
  of the declared run. For a study read through 0.98 and Clopper-Pearson thresholds, a rounding
  flip is very unlikely to change a verdict.
- **Fix:** run all four shards on one machine type, which is the plan. Optionally add the narwhals
  and joblib versions to `shard.json`'s machine record so they appear in the manifest.

**R2-m3. No test pins the new clause columns of `ship-rule.csv`.**
- **Where:** round 1's m3 is implemented, and the `_CLAUSE_OF` mapping covers
  `placebo_fails_benefit` and `global_110_fires`. But no test asserts that the clause rows carry a
  finite value, low and high, or that `low > 0` agrees with `passed` on the "above" clauses.
- **Fix:** add three asserts to `test_the_t_ships_where_it_is_exact_and_every_control_behaves`.

### Nit

**R2-n1. Two rows show negated verdicts with the bounds of the clause they negate.**
- **Where:** `placebo_fails_benefit` and `global_110_fires` report `passed = not clause`, but
  carry the clause's own value and bounds.
- **Fix:** say so in the `ship_rule` docstring, so a reader does not take `low > 0` for a failure.

**R2-n2. The merge does not hold the lock while it replaces the scratch.**
- **Where:** `merge_run` empties and refills the run's scratch outside `driver.host_lock`.
- **What happens:** a concurrent driver on the same key could race it. This is inherited.
- **Fix:** wrap the scratch replacement in `host_lock(scratch)`.

**R2-n3. A shard checks its own prefix for systematic failure.**
- **What happens:** a shard applies `SYSTEMATIC_PREFIX` to its own first replicates of each cell
  (r ≡ i−1 mod k), not to replicates 0 to P−1, so a shard can stop where the unsharded run would
  not, or the reverse. This affects only whether a shard aborts, never what is published: the merge
  runs the unsharded prefix check on the joined checkpoints.
- **Fix:** none needed. Optionally note it in the module docstring.

## Round 1 items in this commit

| item | status |
| --- | --- |
| M1 | Done in `regenerate.py`. Open outside the code (R2-M1). |
| M2 | Fixed (0.70). |
| m1 | Done in `regenerate.py` (the boundary reading, 0.985, and `ships` 0.924). |
| m2 | Done (the outlook paragraph). |
| m3 | Done (statistic, value, low and high columns). Untested (R2-m3). |
| m4 | Harm-row witness good: it fires and stays quiet against `readings.harm_rows`, including the case where the shipped interval is above 0.98. Failure witness weak (R2-m1). |
