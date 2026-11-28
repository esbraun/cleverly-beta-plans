# X11 (n2) study design re-review: `learned-rule-ovb-limits` (r3)

Reviewed: `claude/x11-n2-study` at `aa44118` (`/home/user/cleverly-tmle-n2s`), diff `274fd3b..aa44118`
(r2 fixes in `718cf74`, docs link in `aa44118`), against `study-review-n2-r2.md`, the runner brief,
`guide/studies.md` and `docs/development/method-benchmarking.md`. Scope: are the r2 fixes correct
and complete, and do they add a defect.

**Verdict: the pilot may start.** Every r2 blocker is fixed, and so is every r2 major in its own
terms. One new major comes from the M2 fix. The refusal clause now agrees with the summary under
every perturbation, but no perturbation can ever make it decide a verdict. So the all-study clause
binding will fail for this subject at registration, and none of the four declared reason codes
fits it. The fix can live entirely in shared infrastructure, so it need not block the run. But
choose the route before the run, because the other routes edit the study module (see M1).

Counts: **0 blocker, 1 major, 3 minor, 5 nit.**

Checks run (nothing declared was drawn):

- Design test at `aa44118`: 55 passed, 7 pilot checks skipped (`-n 2`, 39 s). Ruff check and format
  are clean on the five changed Python files. `test_learned_rule_study_harness.py` and
  `test_study_provenance.py -k "ovb or limits or provenance"`: 184 passed.
- Probes, all in `/tmp/claude-0/-home-user/29cbd1d7-040c-5eb2-854c-e5b7734d535d/scratchpad/r3s/`:
  - `nums.py`: refusal-gate and pilot-check arithmetic, pooled and unpooled.
  - `acct3.py`: the driver's order (stamp, drop, reconcile, summarize, account, correct) on the
    smoke's property rows. It jitters them to 200 draws and withholds 12 S5 `z0` draws, then adds a
    synthetic record on S1 and S5. It also runs `differential` and `clause_binding` under the 7
    base kinds and the scale, shift and floor of `withheld`, `limit_covers`, `min_fold_t` and
    `clamped` on `S5_z0_upper__declared`.
  - `hcheck.py`: the property harness check (cap 2) at `aa44118`. Its 272 rows equal the smoke's
    `smoke6/property-harness-check.csv.gz` to rtol 1e-12.
  - `cond_probe.py` and `cond_read.py`: 600 S5 draws on seeds `781_004_000 + r` (fold seed
    + 500,000). Neither stream clashes with a declared or a pilot seed (checked). The probe gives
    conditional coverage by fold t-ratio bin, per end, at the calibration strength.
  - The pilot checks (`../r2/pilot_check2.py`) on the r2 idealized table, and on a copy with one
    refusal of 400 at S6 `natural` (`pilot_one_offS5.csv`).

## Answers to the questions asked

### 1. B1: bounds 0.015 / 0.12, and pooling `REFUSAL_PROBE` into the pilot check

**Fixed.** The run gate passes at most 40 of 4,000 refusals off S5 and 427 at S5. These match
`test_the_refusal_gate_reads_each_cells_bound`: 40 passes and 50 fails off S5; 400 passes and 440
fails at S5. On the r2 idealized pilot, all eight pilot-reading tests now pass.

**Pooling is sound here.** Three reasons:

- *Exchangeable draws.* `tprobe_s5.json` was written at 20:07:54, after the merge of the frozen
  limits head (`2fd5506`, 20:04:07). `git diff 1600256 aa44118 -- src` is empty. The probe called
  `law.measured` on the same S5 law, n and learners. Refusal is the package's `limit_refusal`, so
  the probe and the pilot draw refusals from one distribution. My own 600-draw probe gives `z0`
  30/600 = 5.0% and `z1` 1/600, which agrees with 16/300 and 2/300.
- *No result depends on it.* The probe enters only the sizing check (`refusal_rate`,
  `test_learned_rule_ovb_limits_design.py:891`) and `_reported_draws` (`:788`). The run's gate
  (`refusal_verdicts`, `learned_rule_ovb_limits_properties.py:578`) reads only the run's rows. A
  pooled estimate can make the sizing check optimistic, but it cannot move a verdict.
- *Declared before the pilot.* The count sits in code (`_learned_rule_ovb_limits_law.py:159`)
  before any pilot draw. "Undeclared" applies only to the probe's seeds, and those lie outside every
  declared stream. Nothing in `method-benchmarking.md` or `guide/studies.md` limits sizing
  evidence to the pilot stream.

The cost is the check's sensitivity to a high pilot rate, and it is acceptable. The table below
gives the probability that the S5 `z0` pilot check fails (`nums.py`):

| true rate | run gate passes | check fails, pooled | check fails, pilot only |
| --- | --- | --- | --- |
| 0.053 | 1.000 | 0.000 | 0.024 |
| 0.07 | 1.000 | 0.010 | 0.305 |
| 0.09 | 0.9999 | 0.213 | 0.831 |
| 0.10 | 0.925 | 0.458 | 0.948 |
| 0.11 | 0.265 | 0.707 | 0.988 |

Pooled, the check misses a true 10% about half the time. But a true 10% would have given the
probe 16 or fewer of 300 with probability about 0.005. Together the two sources make 10%
implausible, which is exactly what pooling says.

**The run gates stay correctly sized.** `refusal_gate_pass` models the gate as it runs: a
Clopper-Pearson upper bound at `STUDY.margins.confidence_level` (0.99 two-sided, so the 0.995
quantile) over the cell's surviving draws against `REFUSAL_BOUNDS`. Off S5, the gate passes with
probability 0.93 at a true 0.8% and 0.54 at 1%. At S5, it passes with 0.9999 at 9% and 0.925 at
10%, against a measured 5%. One gap remains: a single refusal off S5 fails the pilot check (m2).

### 2. B2: accounting

**Fixed, and correct end to end.**

- `reported_rows` (`learned_rule_ovb_limits_properties.py:393-419`) drops withheld rows and lowers
  `requested_replicates` by the count. It ranks the kept ids to `0..m-1`, and `SUMMARY_ROWS = reported_rows`
  (`:422`). Both arms of a pair, and every row of a parameter, are withheld together, so the ranks
  stay aligned. That holds for the new `<control>_scale` withholding as well, because `:351-352`
  sets the key on both arms. `paired()` requires both arms to request the same budget, and they do.
- In `acct3.py`, one record costs replicate 150 of S1 and S5. S5 `z0`'s own bound leg then reads
  `requested 188, failed 1` (200 minus 12 withheld, plus 1 lost), never the refusals. The refusal
  clause's worst case moves only by the one lost draw. No verdict moves between "no record" and
  "one record" from the refusals.
- `reconcile` and `exhausted` read the raw stamped rows, which keep the withheld rows, so the id
  checks still hold. `candidates_at_no_loss` in the differential renumbers the raw rows and then
  applies `SUMMARY_ROWS`, which is consistent.
- The tests are real: `test_a_withheld_row_lowers_its_cells_requested_draws` (`:1208`) includes
  the perturbed-`withheld` case. `test_one_recorded_failure_beside_s5s_refusals_is_accounted_as_itself`
  (`:1226`) covers S1 alone and S1 with S5, and requires that no necessity row turns red.

Residue: n1 and n2 below.

### 3. M1: `near_cutoff_suspect`

**The false-alarm rate is controlled.** At the threshold, each criterion fires with probability at
most about 0.5% per row (`nums.py`):

- Two-sided at a true 0.92: 0.0035 at 300 draws, 0.0039 at 900.
- One-sided at a true 0.955: 0.0026 at 300, 0.0047 at 900.

Only S5 `z0`'s two ends will reach 300 draws in (2, 3]. My probe puts 119 of 570 reported draws
there (21%), so about 800 at R = 4,000. `z1` puts 12 of 599 there. The family-wise rate at the
edge is therefore at most about 2%, and at the nominal 0.95 and 0.975 it is essentially zero.

**It is aimed at a cutoff defect, and my probe finds no cutoff-specific shift** (`cond600.json`,
S5 `z0`):

| bin | n | two-sided, lower | one-sided, lower | mean z, lower | two-sided, upper | one-sided, upper | mean z, upper |
| --- | --- | --- | --- | --- | --- | --- | --- |
| (2, 3] | 119 | 0.975 | 0.992 | 0.00 | 0.933 | 0.941 | −0.12 |
| (3, 4] | 281 | 0.936 | 0.972 | −0.10 | 0.950 | 0.961 | −0.14 |
| > 4 | 170 | 0.941 | 0.994 | −0.19 | 0.941 | 0.953 | −0.13 |
| all | 570 | 0.946 | 0.982 | −0.11 | 0.944 | 0.954 | −0.13 |

The mean standardized error of the upper end is about −0.13 in every bin. So the selection on a
small ν̂ that one might expect just past the cutoff does not show at this law. Two weaknesses
remain (m1):

- The trigger misses the r2 failure scenario more often than it catches it.
- A cell-wide one-sided shortfall would read as a cutoff suspect, and the reading has no declared
  outcome when a diagnosis reproduces the shortfall without finding a code defect.

### 4. M2: `refusal_clause()` under the differential

**The agreement is fixed.** `withheld()` keys on the `refusal` text (`:384-390`). In `acct3.py`,
`differential` returns no disagreement under all 19 kinds tried, including the scale, shift and
floor of `withheld` itself. `test_the_declared_refusal_clause_agrees_with_the_summary` covers both
a pass (12 of 200) and a fail (60 of 200). At k = 0 the candidates equal the complete case, so F18
holds.

`limit_covers` scaled ×4 makes a one-sided count larger than its trials. `clopper_pearson` then
returns NaN rather than raising, so the bins publish NaN and nothing crashes. No verdict reads
them.

**But the clause can never be bound.** That is new major M1 below.

### 5. m1 to m5 and the nits of r2

| item | status |
| --- | --- |
| m1 (control borrows a refused scale) | fixed: `control_centers` returns no center (`_learned_rule_ovb_limits_law.py:1225-1258`), and the pair is withheld as `<control>_scale` on both arms; the pilot no longer raises. S5's own `nu_limit` being None on a non-refused read is a `HarnessMismatch`, correctly |
| m2 (necessity power at the pilot bias) | fixed: `_pilot_bias` (`:799`) adds 1.28/√draws |
| m3 (level) | fixed on the page (`level` row) |
| m4 (S5 sentence) | fixed in `LIMIT_ROWS`' comment (`learned_rule_ovb_limits.py:154-156`) and on the page |
| m5 (brief) | fixed: commit `aa44118`, `failure-accounting.csv` listed, the refusal-check caveat no longer needed. See m3 and n4 to n5 below for the remainder |
| n1, n2 | fixed (module docstring, "22 performance tests") |
| n3 | fixed (16 and 2 of 300 on the page, `_law.py:139-145`, README) |
| n4 | fixed: `_reported_draws` sizes each refusing row at R(1 − upper rate) |
| n5 | partly: the keepalive asks for one status line. See m3 |

**The brief** is otherwise complete and mechanical for a Sonnet runner in the cloud. It gives the
exact commit, the commands, the job count and the thread settings. It covers the keepalive, the
relaunch trap, the commit list, the read-only verdict checks (including `refusal_rate_ci_upper`
and `near_cutoff_suspect`), "do not interpret", and "wait after the pilot". Its gaps are m3, n4
and n5.

## Blockers

None.

## Major

### M1. The refusal clause applies on every gated positive but no perturbation can make it decide, so the clause binding fails at registration

- Where: `learned_rule_ovb_limits_properties.py:684-723` (`refusal_clause`) and `:730`, where it
  joins `_calibration_rule`. Its inputs are `refusal_verdicts` (`:578-602`), which reads only
  `withheld(group)` (the `refusal` text) and `len(group)`. The gate that fails is
  `tests/canonical/property_differential.py:1143-1150`
  (`test_each_clause_a_subject_uses_has_its_own_binding_witness`). The reason codes are at
  `:994-999`. The extra kinds are at `property_failures.py:3752-3800`, numeric columns only.
- What: the clause-binding rule (rev 3 §8) needs each applying clause of a subject to have a
  witness, meaning a perturbation under which it alone decides a verdict, or else a verified
  reason. No kind touches the `refusal` text or the row count. The `fixed_at_size` docstring says
  so: "No perturbation changes R". So on a run whose refusal gates pass, the clause is never
  decisive. `acct3.py` shows it: `refusal rate below bound` is used and is not decisive under any
  of the 19 kinds, while its `REFUSAL_UPPER` stays 0.1171 throughout.
- None of the four reason codes fits:
  - `fixed at size` checks that the verdict is the same at every count from 0 to R, but it flips
    between 40 and 41 of 4,000.
  - `implied by` would need another clause that fails wherever this one fails.
  - `unmoved and bound by` needs a control clause over the same threshold.
  - `same module as` needs another subject.

  The r2 advice to "declare the case in the differential's REASONS" therefore has no code to
  declare it under. Before 718cf74 the gate was not a clause, so the differential disagreed. Now
  it agrees but cannot bind.
- Failure scenario: the registering change adds the committed rows. The `property-differential`
  CI job then fails with "unbound clauses: no witness of this subject". The quick ways out are to
  drop the clause from `PROPERTY_RULES`, which reopens r2 M2, or to re-key it on a numeric column.
  Both edit `learned_rule_ovb_limits_properties.py`, a hashed module of the manifest, after it ran.
- Fix: choose before the run. Prefer a route that leaves the study module as it is:
  - (a) Add a shared reason code to `REASON_CHECKS`, for example `unperturbed input`. It would
    verify that no kind of the binding search changes `refusal_draws`, `refusal_rate` or
    `refusal_rate_ci_upper` on any row the clause applies to, and that a named fast-tier test
    decides the clause both ways. `test_the_declared_refusal_clause_agrees_with_the_summary`
    already does the second. Add a row to `clause-binding-reasons.csv` at registration. Only
    `tests/canonical/property_differential.py`, which is not in `STUDY.modules`, changes.
  - (b) Add a text-indicator perturbation kind to `extra_perturbations`, for columns a module
    declares as keyed text. This is broader, and it touches every subject.

  If the thread prefers a route that edits the module, land it before the run. Either way, add a
  synthetic-subject check of `clause_binding` to the design test, so that this does not first
  surface in CI after the run.

## Minor

### m1. `near_cutoff_suspect` misses the r2 scenario half the time, conflates a cell-wide one-sided shortfall with a cutoff defect, and has no outcome for "reproduced, no defect"

- Where: `learned_rule_ovb_limits_properties.py:160-170` and `:637-645`,
  `RED_CELL_READINGS["coverage just past the refusal cutoff"]` (`learned_rule_ovb_limits.py:209-214`),
  and the page's readings row.
- What:
  - *Power.* At 900 bin draws, a symmetric two-sided 0.90 (one-sided 0.95 each side) fires with
    probability 0.30 on the two-sided criterion and about 0.03 on the one-sided one. At 800 draws
    the two-sided figure is 0.26. That case is the r2 scenario. The trigger reliably catches only
    two-sided coverage of 0.88 or less (fire probability 0.87 to 0.92 at 800 to 900 draws), or
    one-sided of 0.93 or less (0.68 to 0.76).
  - *Aim.* The criteria read the bin's absolute level, not its contrast with the rest of the cell.
    The main gate reads no one-sided coverage, and through the bias margin of 0.25 it tolerates a
    one-sided coverage down to about Φ(1.96 − 0.25) ≈ 0.956. A cell whose upper end covers about
    0.95 everywhere would read as a cutoff suspect about 3% of the time. My probe puts S5 `z0`'s
    upper end at 0.954 overall (570 draws, 99% interval about [0.93, 0.975]), with the same mean z
    of about −0.13 in every bin. So the whole cell sits near that edge, not just the bin.
  - *Outcome.* The reading withholds the row "until a diagnosis on fresh seeds finds no defect". It
    does not say what follows when the diagnosis reproduces the low bin and finds no code defect,
    for example a finite-sample property of `FOLD_T_MIN = 2`. That outcome would be decided after
    the run.
- Fix (changes no gate):
  - Publish the (2, 3] bin's difference from the cell's draws above 3, with its interval.
  - Declare that a suspect whose shortfall is not specific to the bin (the difference interval
    covers 0) is routed to the bias-equivalence reading rather than to the cutoff.
  - Declare that a reproduced bin-specific shortfall with no code defect keeps the registry row
    withheld, pending a redesign under a fresh declaration, as for a refusal rate over its bound.
  - On the page, state the shortfall the trigger detects at about 800 draws.

### m2. One refusal of 400 off S5 fails two pilot checks, and the response is not declared

- Where: `refusal_pass` and `refusal_rate` (`test_learned_rule_ovb_limits_design.py:891-923`),
  `test_no_gated_row_refuses_its_limits_beyond_its_bound` (`:946`), and the family product.
- What: the 90% upper bound of 1/400 is 0.0097, and the gate at 0.015 then passes with only
  0.62. On `pilot_one_offS5.csv`, with S6 `natural` at 1/400 on both ends, the refusal check and
  `test_the_gated_family_reaches_the_target_at_the_pilots_spreads` both fail, and the other six
  pass. The run gate itself would pass at that rate with probability 1.
  - The chance is small for `fold_norm_precision`. Normal fits to `tprobe1.json` put P(t ≤ 2)
    below 1e-16 for every gated parameter off S5.
  - But `fold_norm` and `fold_norm_mechanism` refusals have not been probed beyond 12 draws per
    cell.
- Failure scenario: a stray refusal makes the runner report two failing design tests. The thread
  then picks a remedy after seeing the pilot.
- Fix: declare the remedy now, in the test docstring and the brief. A cell off S5 whose refusal
  check fails with at most 2 refusals is extended by `--scenarios <cell> --start 400` (1,200
  draws). An extension pools through the CSV's `draws`, so 1 of 1,600 then passes (upper 0.0024).
  The bounds are not changed.

### m3. The brief omits the guide's first-checkpoint rate check, and its status line lacks "done out of total"

- Where: `runner-brief-n2-study.md:48-51` (keepalive) and the Stage 2 section. The rules are at
  `guide/studies.md:42-46` and `:86-90`.
- What: in the cloud there is no queue thread, so the runner is the one who must compare its
  measured rate at the first checkpoint with the brief's 7.3 CPU-h. It must tell the X11 thread
  when the run is on track to finish more than 50% late. The brief does not ask for this. Its
  status line names "the process is alive, and the last progress line", while the guide asks for
  done out of total as well.
- Fix: add one bullet to Stage 2. "At the first checkpoint, compare the rate with about 2 to 2.5 h
  of wall time on 4 cores. If it projects more than 50% later, tell the X11 thread and keep
  running." Add "done out of total" to the status line.

## Nit

- **n1.** `property_failures.py:3057-3060` builds `requested` from the raw stamped rows. In a
  family-grouped read, such as `rule_bound_necessity`, every non-own cell's allowance is therefore
  `allowed(0.01, 4000)`, not the lowered count. For S5's `level_mask` cells that is about 2 lost
  draws more per cell than the reported count allows. It is shared code and lenient by a hair, so
  note it rather than change it now.
- **n2.** `exhausted` (`property_failures.py:2862`) reads the raw rows. A cell with two or more
  raw rows but fewer than two reported rows would therefore raise in `require_accounted` after the
  whole run, instead of reading `bound exceeded`. That needs nearly every draw of a cell withheld,
  which is implausible here.
- **n3.** `learned_rule_ovb_limits.py:156` (126 characters) and
  `learned_rule_ovb_limits_properties.py:49` (124 characters) are unwrapped comment and docstring
  lines from the edit. Ruff passes, but they break the file's 100-column style.
- **n4.** The brief's push fallback (`:73`, `:117`) is the guide's `push_files`. It cannot carry
  the binary `*.parquet` and `harness.csv.gz` files of Stage 2. Add: "if `push_files` cannot carry
  a binary file, stop and report; do not commit a subset."
- **n5.** The brief says it was "re-smoked on `718cf74`" (`:41-44`), but `smoke6.log` was written
  at 20:50:01, before `718cf74` was committed at 20:55:36. The smoke also skips the property
  summary ("--replicates 2 is not the declared 4000"). I reproduced the property harness rows at
  `aa44118` exactly (`hcheck.py`), and `acct3.py` summarizes and accounts them without error, so
  the claim holds in substance. Reword it to "on the tree committed as `718cf74`; property rows
  reproduced at `aa44118`".

## Fixes confirmed correct

- **B1.** The bounds, `REFUSAL_PROBE`, the pooled `refusal_rate`, `refusal_gate_pass`, and the two
  new unit tests that pin the arithmetic at 0 refusals and at S5's measured rate.
- **B2.** `withheld` keyed on text, `reported_rows` and `SUMMARY_ROWS`, and the end-to-end
  accounting tests.
- **M1 (r2).** Bins publish draws, two-sided coverage with a 99% Clopper-Pearson interval, and
  one-sided coverage with its upper bound. The reading is declared in code, in `RED_CELL_READINGS`,
  in the README and on the page. Its false-alarm rate is about 0.5% per criterion at the threshold.
  The runner quotes it.
- **M2 (r2).** The clause is declared, is S3 with support imputation, and is correct at k = 0 and
  under the k candidates. It agrees with the summary under every perturbation tried. Binding is
  M1 above.
- **m1 to m5, n1 to n4 of r2** as tabled above.
