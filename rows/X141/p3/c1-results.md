# X141 part 3: C1 results (stacked solver against the kron path)

Run by a Sonnet runner from [brief-c1.md](brief-c1.md) on one 4-core cloud container, 12-18,
code frozen at cleverly-tmle 727b72c5 (`tests/diagnostics/x141_p3_c1/run.py`; its module
docstring holds the rules). Records: `c1/` (plans #1710, records-branch commit fff55de2). The
session restarted twice; the run resumed from its records each time and nothing was rerun.

## Controls

Each control installs a defect in the stacked path on two keys a scene (10 keys) and passes
when the comparison catches every key.

| control | defect | keys | caught | blind | errors | result |
| --- | --- | --- | --- | --- | --- | --- |
| score | the stacked score scaled by 1e-6 | 10 | 10 | 0 | 0 | caught |
| final-score | only the returned score moved by 1e-12 relative | 10 | 10 | 0 | 0 | caught |
| weights | loss weights laid out unit-major | 10 | 10 | 0 | 0 | caught |

## Run

1,900 keys expected and recorded, one harness version, 4,300 solves; no mismatch, error,
near tie, fidelity failure, uncalibrated or unconverged solve, and no third fit.

| field | largest gap, stacked against kron |
| --- | --- |
| epsilon | 5.3e-13 |
| targeted | 5.3e-16 |
| score | 6.5e-16 |
| trace | 1.1e-16 |
| loglik | 3.0e-16 |
| hessian_condition | 3.6e-14 |
| epsilon_std_error | 1.3e-14 |

Seconds over all keys: kron 30,707, stacked 30,833 (the keys are dominated by the nuisance
fits; the solver's own time is in [c2-results.md](c2-results.md)).

`src/cleverly/fluctuation/` is unchanged between 727b72c5 and the part 3 branch head
cf33e1d954. The later commits merge main (#1216, the structural fit's `n_jobs` workers, among
others) and add the structural guard's worker term, a worker cell and the docs; none changes
the solver.

## Verdict

C1 passes: the stacked solver matches the kron path on every key, and every control is caught.
Study moved: none.
