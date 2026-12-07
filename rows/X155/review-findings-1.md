# X155 findings review 1

Reviewer: fresh subagent, review of F1, F2, F4 and F5 (blockers and majors), plus F3's severity.
Code under test: `origin/main` `bcf54f01`, exported with `git archive` to `/tmp/x155-review-main`
and imported via `PYTHONPATH` (checked: `cleverly.__file__` is the copy). `git diff 4e57880a
bcf54f01` is empty on `src/cleverly/riesz/` and `bases.py`, so the line numbers in the findings
hold. Every repro ran under `prlimit --as=6000000000` and `timeout`. The R0 cell (about 12 GB) was
not rerun because it needs more than the 6 GB cap.

## X155-F1: confirmed (blocker), finding text accurate

`p01_long_oom.py regime_mean` on main: `planned_fits` returns `at most 2220`. `estimate` raises
`MemoryError` after 14.1 s at 4.17 GB maxrss. The traceback ends at `bases.py:1277 n_terms ->
len(self.terms)` -> `bases.py:1264/1271 Tensor.terms`, nested, which is the location the finding
gives. The second part also holds on a point design. With n = 600 and 8 continuous covariates,
`planned_fits` returns `PlannedFits(fits=730, exact)`, while `estimate` raises R-D4 ("65537
columns ... above the 4,096"), which `riesz/engine.py:308` reaches only inside `_nuisances`. The
proposed count, product of the factors' `n_terms`, is exact, because `terms` emits one name per
pair whether or not either name is the intercept. As asked, I did not review the fix. One
interaction for whoever merges PR #1035: its `_plan_extras` now calls `plan_dictionaries`, which
calls `fit_dictionary` on every fold. With F5's per-row level tuples, the X155 R0 cell run on the
fix branch (see F5) spent 50 s and reached an 11.9 GB peak inside `planned_fits` alone. Either size
R-D4 in the plan without building the levels, or make F5's fix cover the plan path too.

## X155-F2: confirmed (major), but on a different ground than the finding gives

The repro reproduces on main: `p02 ... tensor` gives `PlannedFits(fits=730, exact)`, then a NumPy
`MemoryError: Unable to allocate 3.68 GiB ... (600, 117649, 7)`. The root cause (`direct.py:240`,
`longitudinal.py:273`, guard gated on `fitted.default`) is right. The cited promise is weak,
though. The R-D4 record, the TR (line 156) and SR's R-D4 row all scope the 4,096 limit to the
*default* dictionary, and the row's own `promises.md` D3 says no guard is promised for a declared
one. A 5.8M-column dictionary is also not a likely input. What makes this a major is that a
modest, plausible declared dictionary also dies. Four covariates times `Cosine(..., 10)` gives
14,641 columns. At n = 600 that fit raised a bare `MemoryError` in 4.9 s at 2.3 GB RSS, and
`planned_fits` raised nothing first. That is a crash on a documented option, which is the very
option the R-D4 alternative recommends. Below the limit, a declared tensor of 6,561 columns, and
one of 4,096, each ran more than 500 s at n = 600 without finishing (killed). That is a single run
on a contended machine, so it is indicative only, but the "4,096 the solver accepts" figure may
itself be generous at n = 600. The disposition is right and complete: one guard for every direct
dictionary, sized without naming terms, raised in both plan and fit, with the R-D4 text and the
`DirectRiesz` docstring updated. "Study moved: none" is right, because the registered declared
arms (`main`, `additive`) are far below the limit.

## X155-F3 (minor): severity agreed

The root cause is at `direct.py:480`: `default_rng([seed, fold, index])`, with `index` the
member's position. A 0.12 SE move under relabelling is a seed-dependence invariance break, not
bias beyond Monte Carlo error, so minor is right. I did not rerun this one.

## X155-F4: confirmed (blocker)

`p10b_key_gaps.py` on main reproduces the table digit for digit:

| setting | psi | SE | label |
| --- | --- | --- | --- |
| default | 0.1869 | 0.02825 | `supported` |
| `penalty=5` | 0.1909 | 0.01902 | `supported` |
| `penalty=2` | 0.1916 | 0.02444 | `supported` |
| `penalty=0.01` | 0.1844 | 0.03125 | `supported` |
| `c2=0.99` | 0.1875 | not recorded | `supported` |
| `inner_folds=2` | 0.1897 | not recorded | `supported` |

`penalty=50` and `penalty=1000` raise D8. A separate run of p10's rows shows that a user `Sieve`
of kind `sieve` and `penalty=0.5` also read `supported`. The root cause is correctly located.
`support_options` (`engine.py:249-256`) emits `dictionary_kind(...)`, which returns `"sieve"` for
`None` and for a qualifying user `Sieve` alike, along with `strategy.tuning`. Neither the penalty,
`c2` nor `inner_folds` enters the key. `_DIRECT_RIESZ` (`_support_rows.py:4602`) matches on those
two values alone. The `_riesz_direct_rows` docstring and TR line 280 say the rows cover "the
default dictionary and tuning". Every registered direct arm is built by
`tests/studies/riesz_study_tools.py:293`, where `DICTIONARIES["default"]` is `None` and the
`DirectRiesz` settings are the defaults. A non-default penalty is therefore a composition with no
registered evidence, and the 1/3 smaller SE at `penalty=5` shows it can matter, so blocker holds
under section 1. The disposition is right and covers the point and regimen keys. "Study moved:
none" is right, because the keys of the registered arms do not change.

## X155-F5: confirmed (major), with three corrections

1. **Provenance.** The harness cells in the table did not run on the pinned main. Each
   `record.json` under `/tmp/audit-X155/ladder-direct-linear/` has `cleverly_commit = 726e8889`,
   the F1-fix branch, and `run_r0.sh` sets no `PYTHONPATH`. On that branch the plan stage also
   builds the dictionaries: its R0 `stage_peaks.plan` is 11.9 GB, over 50 s. I reran on main with
   the same generator, L0 and `DirectRiesz(dictionary=Linear(70 continuous))`:
   - n = 10k: 1.44 GB maxrss (analytic: 0.60 GB).
   - n = 30k: 3.73 GB.
   - `planned_fits`: 0.1 to 0.2 s in both runs.

   These match the table's 1.40 GB and 3.66 GB, so the fit-path defect is real on main. The
   finding should name `726e8889` for the cells and state that main was checked at 10k and 30k.
2. **Root cause.** "A declared dictionary never reads `levels`" is wrong.
   `StageDictionary.low_columns` (`dictionary.py:383`) reads the per-column level values from
   `self.levels`. `_low` (`direct.py:398-400`) calls it for any dictionary under
   `tuning="appendix"`, and appendix with a declared dictionary is an allowed, experimental
   composition. So "build them only for the default dictionary" would break that path. The fix
   must keep per-column level sets (cheap) for `low_columns`, and build the joint levels and codes
   only for the default. I confirmed the mechanism directly: `fit_dictionary(Linear(...))` on
   27,000 training rows with 230 binary columns retains about 0.26 GB per fold for a 72 MB
   history, and every fold's `StageDictionary` is kept.
3. **Severity.** The record's `warm.peak_above_data` is 8.7 GB, under the 12 GB blocker line, and
   above 3 GB at R0, so major is right. The table's 11.47 is GiB: the total RSS is 12.31e9 bytes.
   The units should be stated, because the blocker line is 12 GB.

"Study moved: none" is right if the replacement keeps the order of the sorted tuples. It does:
`np.unique(axis=0)` sorts rows lexicographically. Add a witness that the codes are equal, though,
since NaN or -0.0 entries could behave differently in a structured-array unique. Once PR #1035
merges, the fix must also cover the `planned_fits` path (see F1).

## Missed

`promises.md` lists no promise from TR "Diagnostics, assessment and persistence" beyond the
save/load round trip (P9), and `coverage.md` gives none of these a verdict:

- the `representer_frame()` contents: held-out Riesz loss against the zero and cell-only
  representers, largest standardized held-out imbalance, Kish share, and the dictionary and tuning
  per fold;
- `plotting.weights`, and `covariate_balance` of a direct point fit weighting each unit by its
  arm's learned representer, with no null band and with the `band_note` redirect;
- "no report or plot constructs" a mechanism model;
- the load-time validity check: it rejects unknown stage types, missing arrays, stages out of
  order, products that do not match the factors, and scores that do not match their stored
  values; recomputes regimen curves; and rebuilds point estimates and influence curves. This
  needs a tamper witness per rejection, not only an honest round trip.

SR's assessment paragraph (which operations refuse on direct and on analytic fits, with which
code) is probably within R3. Check that R3's p09 covers every named operation.
