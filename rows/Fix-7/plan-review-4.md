# Fix-7 plan review 4 (rev 4)

**Verdict: amend then implement.**

Plans commit read: `d4ed100` (`rows/Fix-7/plan.md` rev 4; diff against rev 3 at `3d68340`). Code:
cleverly-tmle `305c37c`. Scope: the remediation table of plan review 3 and the text those edits
touched. Unchanged sections were not re-reviewed.

Counts: **0 blockers, 1 major, 1 minor, 2 nits.**

Commands ran from `/home/user/cleverly-tmle` with `PYTHONPATH=. .venv/bin/python`, reading the
committed artifacts through `git show 305c37c:...`. Scratch was in `/tmp/claude-0/fix7-review4/`
and was deleted after the review.

## Previous findings

| # | review-3 finding | rev-4 fix | verdict |
| --- | --- | --- | --- |
| 1 | "entirely above 1" cannot fail; sampled row read against I2-F backwards | table split into "with" and "no independent evidence" rows; sampled row read against the I2-F trials' 99% interval; "confirmed by I2-F" dropped | **partly**. Both new rows can fail with a reachable outcome (checked below), and the I2-F interval can be computed from the committed `trials.csv`. The owner-close condition in the readings table was not updated, so neither new failure blocks the close (new finding 1). The paragraph and the table disagree on which row governs a sampled interval below 1 (new finding 2) |
| 2 | second-clause test reads a prefix the regeneration overwrites | 31 pilot readings frozen as a constant, transcribed from `properties.csv` at `305c37c` | fixed. The per-replicate seed argument is stated in Part E ("the study's streams are per replicate"), so the frozen prefix is the first 2,000 draws of the new run |
| 3 | stale `PENDING_REASON`, `:1109`, README | all three rewritten, record fields kept | fixed. `manifest.py:428` writes the reason from the record and `:479` compares it with the regenerated manifest, so the rewrite is consistent. No unit test pins the old text |
| 4 | prefix-conditional model not fixed | helper spread with `SE_NOISE` = 0.03 declared; `R_CAL` = 4,400 | fixed. Reproduced below. The Part E budget paragraph was not updated (nit 3) |
| 5 | diagnosis trigger | a confirmed departure is a prefix SE-ratio interval that excludes 1; the 6,000 threshold is gone | fixed in substance. The coverage half of the trigger is left out (nit 4) |
| 6 | "a coverage above 0.99" | clause removed and replaced by the 1.07 trigger | fixed |
| 7 | six-cell row used the unconditional figure | row heading says "unconditional", reading quotes 0.905 or more given the prefix | fixed. The clustered cell's 0.93 given its prefix is quoted |
| 8 | "rise to 3,600 too" | 4,400 | fixed |
| 9 | `R_LADDER` row | left as it is | no finding (the option review 3 allowed) |

## R_CAL = 4,400, recomputed

The model is the plan's: each of the 31 calibration cells of the committed
`tests/canonical/adaptive_iptw/properties.csv` (30 `interval_calibration` and 1
`simultaneous_coverage`, all at 2,000 draws) is a prefix taken as the plug-in truth. The `m = R -
2,000` new draws give the spread `(m/R) · r · sqrt(1/(2(m-1)) + 0.03²/m)`, and the 99% half width is
`z · r · sqrt(1/(2(R-1)) + 0.03²/R)`. Coverage is treated the same way, and the band row is read on
coverage only. The family at target uses `calibration_pass_probability` at a true ratio of 1.

```
R     family at target  cells < 0.90  lowest cells given their prefix
3600  0.9767            1             known_clustered 0.859, ey_s one_step_known_regimes 0.905, ey_s known_regimes 0.936, or one_step_known_arms 0.962
4000  0.9930            1             known_clustered 0.898, 0.933, 0.957, 0.975
4400  0.9980            0             known_clustered 0.926, 0.953, 0.971, 0.984
prefix SE-ratio intervals that exclude 1: 0 of 30; coverage intervals that exclude 0.95: 0 of 31
unconditional at 3,600 (plug-in = prefix): clustered 0.764, then six green cells 0.808 to 0.891
```

All three claims hold. The clustered cell is 0.93 at 4,400 given its prefix, and 0.898 at 4,000, so
4,400 is the smallest multiple of 400 that clears it. The six cells that are green today are at
0.905 or more at 3,600 given their prefixes. The family at target is 0.998 at 4,400. The six cells
the readings table describes as "unconditional ... below 0.90 at 3,600" are exactly the six at 0.808
to 0.891, so the description picks out the right cells.

## The two new Part D rows can fail

**The I2-F interval can be computed.** `tests/canonical/refuter_sampled/trials.csv` at `305c37c`
has 1,000 `I2-F` rows. Each has `full_estimate` and `full_std_error`, `sample_applied` is false on
all of them, and none is missing. The SE ratio is a mean SE over an empirical SD, so it needs no
truth. Read through `performance.se_ratio_interval` with the `refuter-sampled` record (10,000
bootstrap draws), it gives:

```
ratio 1.0152 (roadmap: 1.015)
99% interval  seed 1: 0.9577 to 1.0816   seed 2: 0.9574 to 1.0823   resampling_seed: 0.9592 to 1.0793
```

**Each row has a reachable failing outcome.** The review-3 log model was used: a 200-draw prefix at
the committed ratio, 800 new draws at a true ratio, and a 99% half width of `2.576/sqrt(2,000)`. The
table gives the probability that the 1,000-draw lower limit is above the threshold.

```
row (prefix)                    threshold  true 1.00  1.05   1.10   1.15   1.20
sampled gaussian/ate (1.197)    1.082      0.000      0.001  0.113  0.714  -
longitudinal end_of_study (0.927)  1.07    0.000      0.000  0.001  0.077  0.608
longitudinal survival (0.999)   1.07       0.000      0.000  0.007  0.249  0.847
point binomial (1.046)          1.07       0.000      0.000  0.023  0.413  0.931
point gaussian (1.009)          1.07       0.000      0.000  0.009  0.279  0.868
band point (1.015)              1.07       0.000      0.000  0.011  0.299  0.880
```

Both failure outcomes are reachable inside the truth gate's SE screen [0.80, 1.20], and both have
essentially no false-alarm rate at calibration. Their power is low below a true ratio of about
1.15. That follows from the declared 1.07 threshold and from a test on the lower limit at 1,000
draws, which the plan chose, so it is not a finding. The "with independent evidence" row also fails
downward (upper limit below 0.958), but the "entirely below 1" row already covers that case.

## New findings

### 1. Major: the owner-close condition still reads only "below 1", so the new failures do not block the close

Evidence: the readings table's refuter row (plan line 393) still says "owner closes if all six pass
and no row's SE-ratio interval lies below 1 (or a diagnosis of one finds no defect)". Review 3,
finding 1, named that sentence as the reason the upward reading could not fail. Rev 4 adds two
upward defect suspects: a sampled interval disjoint from I2-F's, and a whole interval above 1.07 on
the other five rows. Part D says the disjoint case is "diagnosed before the owner closes", but the
close condition in the readings table does not say so. The 1.07 row says "a defect suspect" and
says nothing about when the suspect is diagnosed. As written, the declared close rule lets the owner
close over either outcome.

Remediation: change the close condition to "owner closes if all six pass and no row reads a defect
suspect in Part D's SE-ratio table (or a diagnosis of each suspect finds no defect)". In the 1.07
row, state the same consequence as in the below-1 row: diagnosed with paired fresh-seed arms before
the owner closes.

### 2. Minor: the sampled row's paragraph and the table conflict below 1

Evidence: the table puts independent evidence under "entirely above 1" only. The paragraph says the
sampled interval is read against I2-F "above 1 or not", with "overlapping means the two agree". An
interval such as 0.96 to 0.99 lies below 1 (a defect suspect by row 1) and overlaps I2-F's 0.958 to
1.082 (agreement by the paragraph). Given the prefix of 1.197, this needs a true ratio near 0.9, so
it is unlikely, but the declaration has to say which reading wins before the run.

Remediation: say "when above 1" in the paragraph, so that the below-1 row governs every row,
including the sampled one. Also name the bootstrap seed of the I2-F interval, for example the
study's `resampling_seed`. The upper limit moves by about 0.003 between seeds (1.079 to 1.082), and
that difference is on the decision boundary.

### 3. Nit: the Part E budget paragraph still gives 9 to 10 CPU-h

Plan line 336 still says "about 9 to 10 CPU-h" from the appendix A9 proxy, which was computed at the
rev-3 sizes. The summary table now says "~11 CPU-h" at `R_CAL` = 4,400. Make the two agree, and say
which sizes the proxy was scaled to.

### 4. Nit: the confirmed-departure test leaves out the coverage half

Review 3 asked to diagnose a cell "whose prefix SE-ratio interval excludes 1, or whose coverage
interval excludes 0.95". Rev 4 defines a confirmed departure by the SE ratio only. No committed
cell's coverage interval excludes 0.95 (0 of 31), so the outcome is unchanged. Add the coverage
clause, so that the design test's frozen table checks both.

## Remediation (plan rev 5)

| finding | outcome | section changed | note |
| --- | --- | --- | --- |
| major: owner-close condition | adopted | section 5 refuter row | closes only with no defect suspect under the Part D table, or each diagnosed clean; diagnosis after the run, before the registration PR |
| minor: sampled-row direction, seed | adopted | Part D table and paragraph | the independent-evidence row applies in any direction and comes first; seed declared |
| nit: budget | adopted | Part E | about 11 CPU-h |
| nit: coverage clause | adopted | Part E | confirmed departure includes a coverage interval excluding 0.95 |
