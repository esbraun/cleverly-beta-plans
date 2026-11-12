# X97 `conditional-projection` fresh declaration: design review

Reviewed: cleverly-tmle `claude/project-thread-guuuq5` at e958204 (the tree is clean and HEAD is
e958204), plan rev 2.2 section 5.2, and the latest entry in `progress.md`. I worked read-only on
the repo; my probes are `c1_numbers.py` and `c2_replay.py` (with `c2_replay.out`) in this
directory. `tests/unit/test_conditional_projection_design.py` passes (33 tests).

## Verdict: queue as is

The only fix is to the queue command, not to the declaration: the plan's command is bash syntax
and fails in PowerShell (F1). The declaration itself needs no change.

Main finding: I replayed the committed run's replicates on the current code and stack (numpy
2.5.4, pandas 3.1.1). All 17 groups other than `assess_score_2k` reproduce the committed
`property-replicates.parquet` **bit for bit** (`c2_replay.out`):
- 2 replicates per group, 1 for `weighted_sl_2k`;
- 120 rows, with a maximum |difference| of 0 in both the estimate and the SE.

The 61 cells outside `assess_score_2k` all passed in the committed run. If the run reproduces
bits on the runner, they will pass again with essentially no new risk.
`assess_score_2k` moves by at most 2.5e-4 in an estimate (about 0.03 SD) and 2.7e-4 relative in
the SE.

## 1. The three `assess_score_2k` cells under the TMLE

- **Truth.** `cp.truth("assess")` is the score's risk difference against the constant,
  R(s) + ATE^2, plus the (1, s) calibration: 0.024503, -0.001906 and 0.366919. These are
  identical to `score_assessment.truth(...)["S_*"]` for the same score and law. My earlier
  oracle Monte Carlo (15,000 draws, `p8_diff_oracle.out`) confirms them:
  - risk difference: MC mean 0.024993, which is the truth plus the predicted ATE^2 bias of
    4.8e-4;
  - slope: MC 0.36670 +- 0.00101.

  The TMLE's substitution estimate, R_n(s) + ATE_n^2, targets the same quantity.
- **Gates.** The cells keep the calibration rule (the SE-ratio band [0.93, 1.07] and the coverage
  band). That fits the TMLE: it has the same influence curve as the one-step, it is a difference
  scale, and with correct nuisances it has no reduced-span path. No bias gate reads the
  difference-scale ATE^2 term, which is about 0.05 SD; the old run read 0.050 and the pilot
  0.088.
- **Pass probabilities.** At the TMLE pilot ratios 1.0085, 1.0061 and 1.0049 the cells pass
  with probability 0.9996, 0.9998 and 0.9999 at R = 4,800. The one-step run read 1.003, 1.000
  and 1.000, and the TMLE estimates differ from it by about 0.03 SD.
- **Controls.** None are declared on these cells, before or now. That is acceptable for a
  calibration claim. These cells cannot tell the TMLE from the one-step on a correctly specified
  law. The tests that show the estimator is the TMLE are X97's own unit tests (T1 to T18) and
  the `score-assessment` study, not these cells. Say so on the evidence page.

## 2. Is `R_GLM` = 4,800 adequate? (`c1_numbers.py`)

| reading | R_GLM 4,800 | 5,200 | 6,000 | 7,200 | 9,600 |
| --- | --- | --- | --- | --- | --- |
| pooled (declared rule) | **0.9617** | 0.9624 | 0.9626 | 0.9627 | 0.9627 |
| row by row at pilot ratios | 0.7792 | | | | |
| row by row at the committed run's ratios (4,800 draws each, now known to be bit-identical code) | 0.7736 | 0.8256 | 0.8933 | 0.9421 | 0.969 |

- The pooled family reproduces at 0.9617. The family at ratio 1 is 0.9964. Every cell's pass at
  ratio 1 is about 1.
- The pooled family plateaus at about 0.963 because the three `weighted_sl_2k` cells
  (R_ENSEMBLE = 3,600, pooled ratio 1.012, about 0.987 each) bind, not `R_GLM`. Raising `R_GLM`
  cannot help, so 4,800 is adequate under the declared rule.
- The row-by-row readings are low because of single cells such as:
  - `crr_1k` intercept: pilot 1.004, committed run 0.967;
  - `obs_4k` W1: 1.018 against 0.974.

  The two independent readings disagree in direction, which is the noise the pooled rule is
  there to absorb. Pooling the two readings for `crr_1k` intercept gives about 0.979, a pass of
  about 0.989.
- Other gates:
  - power 0.933, pass 1.0;
  - type-I pass about 1;
  - `slow_1k` bias pass 0.9998 at the pilot bias, 0.943 at 0.19;
  - every control detects with probability 1.0.

## 3. Risk of a misrouted red in the unchanged groups

The replay shows that neither the 543 commits nor the newer stack changed any result outside
`assess_score_2k`. A full rerun on bit-reproducing hardware therefore rewrites the committed
verdicts, all 64 of which passed. Against the new pilot, the expected false-red probability is
the pooled 0.038. On the evidence of the committed run itself it is far lower, because 61 cells
would come back identical.

Residual risk: the local machine runs Windows, and its BLAS or OS may not reproduce the bits.
Results would then be statistically equivalent, and the pooled reading prices that.

Of the committed cells, the ones nearest an edge are `crr_1k` intercept (SE-ratio lower end
0.940) and `slow_1k` intercept (bias 0.160, upper end about 0.197; the declared `slow_1k`
exception covers it). Two cases:
- A red calibration row whose interval contains 1 has the finite-sample route.
- A row like `crr_1k` intercept, whose interval sits wholly below 1 at about 0.967, would read
  as a defect suspect. Its probability is about 1% at the pooled estimate.

I found no misrouting the reading would cause.

Observation (no change, for the record): rev 2.2 section 5.2 justifies the full route partly by
"the projection's own path has changed". The replay shows the path's *results* did not change.
The route still stands on its other grounds: tooling, and the stack recorded in the manifest.

## 4. Declaration, reading and the PowerShell command

- **The change is declared before any run.** e958204 holds:
  - the spliced pilot rows (only lines 32 to 34 differ from the previous commit);
  - the design test pins (0.9617, 0.7792 and the three ratios);
  - the `regenerate.py` docstring, which names the change, the reason and the re-read rows.
- **The red-cell reading is unchanged and declared.** It covers the calibration finite-sample
  route, the `slow_1k` exception and control reds.

- **F1 (fix the queue row and brief; the declaration does not change).** The plan's 5.2 command
  sets variables with the bash prefix `OMP_NUM_THREADS=1 ... python -m ...`. PowerShell does not
  accept that syntax, and the run guard refuses unless all five variables equal 1. In
  PowerShell, from `C:\Users\erics\Documents\Projects\cleverly-tmle` at e958204:

  ```powershell
  $env:OMP_NUM_THREADS="1"; $env:OPENBLAS_NUM_THREADS="1"; $env:MKL_NUM_THREADS="1"
  $env:VECLIB_MAXIMUM_THREADS="1"; $env:NUMEXPR_NUM_THREADS="1"
  .\.venv\Scripts\python.exe -c "import cleverly; print(cleverly.__file__)"   # must be this clone's src
  .\.venv\Scripts\python.exe -m tests.canonical.conditional_projection.regenerate --output C:\Users\erics\cp-x97-run --jobs 16
  ```

  - `--output` must be an empty directory outside the repository.
  - Do not pass `--replicates`.
  - The tree must be clean and HEAD equal to its upstream. The clone has `autocrlf=true`, so
    check `git status -s` is empty before starting.
  - If the brief stays in Git Bash, the bash form works there instead.
- **Budget.** 50.75 CPU-h by the module's model (`design_numbers()["cost"]`), 3.17 h on 16
  cores ideal; `weighted_sl_2k` is 43.8 CPU-h of that. The replay timed `weighted_sl_2k` at
  25 s per fit here against the declared 43.8 s, so the budget is conservative. The queue row's
  60 CPU-h holds.

## 5. Running without the registry, descriptions or `EXEMPT_STUDIES` edits

`conditional-projection` is already a registered study, and its cell descriptions exist,
`assess_score_2k`'s included. The declared run passes the modules straight to
`declared_run.run` and reads none of the three. The implementer's smoke of the verdict path
(64 cells) and the driver smoke (`--replicates 2`) agree. Nothing blocks the run.

## Nits

- **N1.** Section 5.2 says the item is filed only after every input-moving change has landed.
  The score-assessment fixes (a0b8b3d, 804cfea) touched `effect_curves.py` on a0b8b3d. Any
  further X97 change to `effect_curves.py`, `_pooled_targeting.py` or `study.assess_score`
  before the queue run would make the queue commit stale, so the queue row should name the
  final commit.
- **N2.** The cost model's seconds are the older single-thread measurements and are
  conservative (assess 0.15 s measured against 0.30 declared; `weighted_sl_2k` 25 s here
  against 43.8). No change.
