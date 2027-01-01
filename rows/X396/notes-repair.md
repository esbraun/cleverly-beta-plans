# X396 · Mixed interval notes

**Main users can already lose the whole summary.** On `30b94302`, a skew-widened static risk ratio (RR) and a second skew-widened estimate trigger `ValueError: two notes share a code`. The fit succeeds. Both notes claim `skew_widened`.

| Beside static RR on main | One fit | Three repeats |
| --- | --- | --- |
| ATE | Crashes | Renders, including after reload |
| PAR or PAF, each separately | Crashes | Crashes |
| ATE, PAR and PAF together | Crashes | Crashes |

- On the 2,000-row, five-fold example, RR uses `log_skew_t`. ATE uses `skew_t` with its two arm means. The median on main lacks those components and uses `identity`. PAR and PAF retain `skew_t`. ATT and ATC use `identity` in both runs.
- A policy ratio can use `log_skew_t`, but `ratio()` returns a separate estimate. The regime fit rejects arm `rr` with `interventions=`. Mediation reports its own effects. Even the skewed indirect ratio has no static RR marker. Neither route puts both notes in one summary.
- At `58e9202d` the repeated ATE also uses `skew_t`. The RR and ATE summary failed both fresh and reloaded. All eight combinations of RR with ATE, PAR, PAF or all three at one or three repeats failed before repair.

## Repair and regression checks

- `src/cleverly/_summary/_estimates.py:851–880` now joins the applicable explanations with one space and emits one note. Each keeps its own names and original wording. No inference or renderer changed.
- `tests/unit/test_summary_contract.py:490–524` pairs RR with ATE, PAR, PAF and all three, each at one and three repeats. Each case checks the scales and the named explanations against the two groups rendered separately, then checks one occurrence in plain text and HTML before and after file save/load.
- `mutate.py` restored one append per explanation in memory. All eight cases caught the duplicate on the first summary. The unmutated cases exercised both renderings and reload.
- For RR, ATE, PAR and PAF fitted alone with three repeats, all eight SHA-256 digests of complete text and HTML summaries matched before and after repair.
- The repeated RR and ATE result gave a 2 × 18 frame. Forest, influence, overlap, balance, calibration and repeats drew on Agg and returned plot notes both fresh and reloaded.

## Other note codes

- `sites.py` enumerated constructors, helper returns, assignments and appends in both files. Only `skew_widened` had two producers before repair. The loop at `_estimates.py:818–825` uses three distinct codes, `policy_tie`, `one_sided_rule` and `one_treatment_rule`.
- Lines 751–925 group names or sentences before each append. Row and cluster explanations share one `curve_t`, reference alternatives select one `t_reference`, and regret allowance and copied regret have different codes. The population and regret helpers each feed one append.
- `src/cleverly/_summary/__init__.py:233,366–376` constructs the requested code, checks uniqueness and sorts supplied notes. It adds none independently. No other collision found.

## Commands and limits

Scripts and output are in `rows/X396/evidence/notes-repair/`. Each script checks the imported library against the working tree, with that tree's src and root on PYTHONPATH.

- `python probe.py` on main ended with the single `iie_rr` explanation. Compare `main.txt`, `before.txt` and `repaired.txt`. On the repair, `python probe.py --plots` ended with `Frame and six plots passed before and after reload`.
- `python sites.py` ended with the three loop codes above in `sites-before.txt` and `sites.txt`. `python mutate.py` ended with `All eight cases rejected the second note` in `mutation.txt`.
- The interrupted run tested the same diff. `python -m pytest -q -n 3 --dist loadgroup -p no:cacheprovider --basetemp <fresh>` on unit `*summary*.py` and `test_support_reason_text.py` gave `4241 passed, 42 warnings in 126.13s (0:02:06)`.
- Same pytest options with `CLEVERLY_TEST_TIER=static` on `tests/unit` gave `15 failed, 12376 passed, 1 skipped in 202.87s (0:03:22)`. Only failed cases on base gave `15 failed in 51.33s`. The same 13 `test_ci_scope_sites.py` cases could not start bash and two `test_red_cell_ledger.py` cases lacked `continuous_time_longitudinal/longitudinal-rows.csv.gz` (marked S by `git ls-files -t`).
- `python -m mypy` on both edited files gave `Found 2 errors in 1 file (checked 2 source files)`. The missing annotation and spread-name argument in `test_summary_contract.py:60,631` match base lines 59 and 593 (`Found 2 errors in 1 file (checked 1 source file)`).
- `git diff --check -- src tests/unit` was clean. `python -m ruff check --no-cache .` gave `All checks passed!`. `python -m ruff format --no-cache --check .` gave `4136 files already formatted`.
- In plans, `python tools/plans_check.py` gave `plans-check: 0 error(s), 5 warning(s)` for unavailable archive commits.
- No open question about the repair. The examples establish reachability. I did not measure frequency. No full suite or study reruns. CI retains absent study data checks, `test_method_evidence.py` and installed-package checks in `test_package_metadata.py`, `test_plotting_diagnostics.py` and `test_refute_checkpoint.py`.
