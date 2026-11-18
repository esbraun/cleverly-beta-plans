# Fix-9 `mtp-density-tails`: design re-review of plan rev 3.5 as applied

Reviewed: cleverly-tmle `git diff b053ebca e3c42ffa` (commits 2653adee and e3c42ffa), plan rev
3.5's disposition table (plans `ec48271`), `runner-brief-pilots-B.md`, and the parts table in
`study-cells.md`. Probes and their outputs are in `rows/Fix-9/probes/design-review-2/`.

## Verdict: launch pilot set B

None of the findings blocks set B. Every finding of the first review is addressed, and I judge all
five of the implementer's departures acceptable. I recommend one change before the declaration
(departure 2). Nothing loosens a gate. Set B reads no declared sample. Set A's labels do not read
the grid, and their rows at `b053ebca` stay valid.

| severity | count |
| --- | --- |
| blocking | 0 |
| non-blocking: should fix before the declaration | 3 |
| non-blocking: nit | 3 |

## Checks run at `e3c42ffa`

All commands ran in a detached worktree with `PYTHONPATH=src` and `OMP_NUM_THREADS=1`.

| command | result |
| --- | --- |
| `pytest tests/unit/test_mtp_density_tails_study_design.py tests/unit/test_density_reconstruction.py` | 98 passed, 8 skipped (7 pilot tests, 1 readings test) |
| `pytest tests/canonical/property_differential.py -k mtp_density_tails` | 81 passed |
| `pytest -n 2 tests/unit/test_study_provenance.py tests/unit/test_property_failures.py tests/unit/test_declared_run.py` | 630 passed |
| `pytest tests/unit/test_method_evidence.py -k "TestDeclaredRules or TestPropertyDifferential"` | 10 passed |
| `set_a_invariance.py calibration_classifier_G classifier_T_n2000`, run at `b053ebca` and at `e3c42ffa` | the rows are bit-identical: classifier G estimate 0.8127533118929477, SE 0.04880129786511568; T ratio errors 0.07051893878665937 (steps) and 0.08926629541260918 (no steps) |
| `signature_draws.py`: the broken-reading booster on draws 0 to 11 of the control's stream | breaches on 0, 4, 8 and 10 (errors 2.01, 10.03, 2.14, 1.41). Each breach fails mark 1 (exact error 0.51, 0.85, 0.21, 0.33 against 0.15) |

## The departures

### 1. The noise-control bound computed from the control count: accept

`noise_detection_bound(R)` solves `t / sqrt(1 + t^2) x (1 + 2.576 / sqrt(2R)) = 0.93` for `t`. At
the 1,000 control draws it gives 1.847, and at 3,200 it gives 2.077. My 2.07 assumed controls
derived from 3,200 positive draws. The controls now have their own 1,000 draws, so 1.85 is the
right bound and the stricter one.

Two follow-ups:

- **(a) Should fix: the check passes an arm whose control has only half its power.** The pilot
  check asserts `spread < bound`. At `t` = 1.85 the noise control's expected upper limit sits
  exactly at 0.93, so the control is detected with probability 0.5. For power 0.99, allow for the
  SE ratio's own spread (about `r / sqrt(2 x 1,000)` = 0.02): the ratio must reach about
  0.879 - 2.33 x 0.019 = 0.835, which is `t` of about 1.5. Assert the arm's pilot SD against that
  power-0.99 bound. The longitudinal-mtp classifier cell reads about `t` = 1.0 (its noise-control
  ratio is 0.68), so this is unlikely to bind. It is stricter, not looser.
- Plan lines 87 and 1778 still say 2.07. Update them to 1.85 at 1,000 draws (nit).

### 2. The signature control's draws 0, 4 and 8: change it before the declaration

Conditioning on a breach is legitimate. The control's claim is about breaches ("on breaches made
by a deliberately broken reading, at least one mark fails"), so its population is breaching
draws. What must be blind is the choice among them. "Draws 0, 4 and 8", chosen after seeing which
draws breach, is a rule fitted to the outcome, and it leaves out draw 10, the fourth breach in the
same window. I checked draw 10: it fails mark 1 too, so nothing is hidden.

The cleaner definition is a conditional claim over a fixed draw set, with a floor on how many
breaches it holds: "on draws 0 to 11 of `design_signature`, the broken reading breaches on at least
3, and every breach fails at least one mark". On the current stream that reads 4 breaches, all of
which fail mark 1. A breach-rate claim, such as "the broken reading breaches at least k of N", is
not needed, because the control tests the marks, not the breach rate. The fit costs about 12 x 20 s.

Classed as should-fix: the result stands either way, but the declared definition should not name
draws chosen after the fact.

### 3. The seed test asserts distinctness within each law and size, plus a coincidence count: accept

With about 104,000 seeds in a 32-bit space, the expected number of coincident values is
`104k^2 / 2^33`, about 1.3. Full distinctness would hold only about a quarter of the time. Making
it hold would mean changing the shared seed derivation, which is out of scope.

A coincidence across laws or sizes draws a different sample. The test now asserts the two things
that matter:

- no two cells or pilots share a `(law, n, seed)`;
- coincidences are below the Poisson 0.9999 quantile, both within the study and against every
  other registered study's primaries.

The test also checks that the `efficiency_noise` streams are disjoint from every sample seed.

A seed coincidence on the same law at two sizes (for example G at 2,000 and at 20,000) shares the
leading `W1` values, because `Generator.standard_normal` fills its output in order. Everything
drawn after `W1` is offset and differs, so the samples are not the same and the correlation is
negligible. The test allows it; I record it here and do not ask for a change.

### 4. W4f's tolerances, the B and U comparison, and the stacked tail share: accept

- **W4f(b), at least 20 rows and a gap of at most 0.08.** The invariant is the floor
  (`TAIL_ROWS` = 20), so "at least 20" is the exact statement. The 0.08 bound against the measured
  0.0612 leaves room for library drift (CLAUDE.md, "Tests and tooling"). The factor-1 mutation
  reads 1 row and a gap above 0.1, against the shipped 0.0612. Mutation (ii) sets the factor to
  `inf` and checks the other direction: a far dose must not be absorbed. The witness has a nonzero
  case and a control that fails in each direction.
- **The B and U support reading compared against the pre-fix reading.** `regenerate.py` at
  `b053ebca` already says "the pre-fix reading's". Plan 5.1 line 1862's "the shipped route's"
  uses "shipped" in the plan's older sense, the route before the fix. Same claim; reword that
  line (nit).
- **The stacked tail reading at 10% of 5 draws allows 0 breaches.** `int(0.1 x 5)` = 0 is the
  literal reading of "at most 10%" and the strict one. The reading is reported, and any breach
  goes through the signature.

### 5. Pilot part B-2 removed: confirmed

The `control_density_G`, `control_classifier_G` and `control_LTMLE` streams are declared-run
draws (`stream_seed(STUDY, "property_sample", "interval_calibration", <stream>, r)`). Running them
before the declaration would show declared results before the reading is fixed. They appear only
in `RUNNER_PARTS` P4 and P7, and in no pilot label. `runner-brief-pilots-B.md` lists 51 pilot
labels and no stream.

## Other checks

### Nothing games a gate

Every threshold, margin and count is unchanged:

- the `ic_gap` bounds and fall, the cluster floor and ceiling;
- `SHRUNKEN_SE_FACTOR`, the calibration margins, R = 3,200, the 80 and 30 gap draws and the
  control R of 1,000.

Every change since `b053ebca` adds evidence or makes a check stricter:

- the 3,000-draw tail and dose pilots;
- the own-seed controls;
- the frozen ceilings, now read by `reported_readings`;
- the whole-study floor of 0.90, which has no escape;
- the extension rule's stop at a departure or at the cap. An arm at the cap enters only through a
  recorded `DIAGNOSED_AT_CAP` diagnosis, and still counts toward the whole-study floor.

The grid change is a method fix, with witness W4f and mutations in both directions. The
clause-binding witness for "se ratio below band" and "noise se ratio below band" changed from
`se_high` to `none`. The control cells now carry their own rows, so each clause decides its
verdict unperturbed. That is a witness, not a loss, and the differential passes (81 of 81).

Moving the classifier arm on S to reported happened before the declaration, on an instrument
ground (the first review's finding 3), with its cells, seeds and pilot unchanged. It removes the
claim; it does not ease one. **Should fix:** docs and the grid row must say the classifier route's
calibration is evidenced on G and T, and on S only as a reported reading.

### Set B reads no declared sample

Every pilot draw takes `stream_seed(STUDY, "pilot", label, r)`. The seed test, which passes,
asserts that no pilot `(law, n, seed)` equals any declared one, covering every label at full count
with three extensions. The tail and dose labels are pilot labels. They do not read the declared
`ic_gap` streams.

### Set A stays valid

The grid change touches `_refine`, which only `bin_edges` and `isolated_dose_clusters` call. On
the classifier route and the longitudinal `ratio=None` route, the grid enters only through
`warn_isolated_clusters` (`_ratio_route.py:184-195`). That is a `DataWarning`, with no numeric
effect, and the fits suppress it.

The `_nuisance.py:2093` and `sequential.py:2231` calls run only on density fits. So set A's
recorded rows (estimate, SE, coverage, ratio error, seconds) cannot move. The bit-identical rows
above confirm it for a classifier calibration fit and a classifier ratio label. The cluster
readings that do read the grid run in set B, at `e3c42ffa`.

## Remaining non-blocking items

- **Should fix:** 2(a), the noise-power margin.
- **Should fix:** departure 2, the fixed draw set.
- **Should fix:** the S-reported wording in docs and the grid row.
- **Nit: stale rows in `study-cells.md`.** Lines 28-29 still give the old splits (`LTMLE` in 3
  ranges, `SDR` in 5) beside the new parts table (2 and 4). Checkpoints are per key, so mixing them
  changes no draw, but it could duplicate work. Delete the old commands.
- **Nit:** plan lines 87 and 1778 (2.07), and line 1862 ("shipped route's").
- **Nit: the G-and-T cluster pooling.** `cluster_pass` pools the four G and T dose pilots equally
  (3,000 draws each), while the declared clause weights them 80, 80, 30 and 30. Both rates are
  near zero, so this cannot bind. Weight the pooled rate by the declared shares if you touch it.
