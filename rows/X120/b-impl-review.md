# Review of X120 (b) implementation: `discharge-to-readmission`

Commit `01756164` on main `f430d8f1`. Runs: `test_documentation_runtime.py -k discharge` 9 passed;
same with `-m slow` 1 passed; `test_documentation_links.py` passed; `render_for_reader_review.py`
PASS, 1,978 of 2,000 main-path words; `test_documentation_prose.py` **fails**. Probes `p1.py` and `p2.py`
are in the session scratchpad under `probe/`.

## Findings

1. **Blocker: the prose gate fails.** `test_every_finding_carries_a_judgment` reports three
   unjudged `paragraph-length` findings, each 7 sentences: `balance-reading` paragraph 1 (the added
   "The first figure draws every gap the cell prints."), `restricted-reading` paragraph 1, and
   `refute-reading` paragraph 1. These also break the six-sentence rule, so accepting them in the
   ledger is wrong. Fix: split or trim each paragraph, then rerun `python -m tests.prose`.

2. **Should-fix: the `ConvergenceWarning` filter in `restricted` hides more than its comment
   says.** The filter is by category alone. `cleverly.exceptions.ConvergenceWarning` is also the
   targeting non-convergence warning (`fluctuation/one_step.py:316`, `longitudinal/sequential.py:4303`),
   and the exact fit is a one-step TMLE. The captured warnings are `CoxHazard('main')` ×1 and
   `CoxHazard('treatment')` ×4: "did not reach a score below 1e-10 in 100 Newton steps". Nothing
   shows these come from the censoring models, so the stated cause ("every dropout falls on one of
   three days") is unverified, and `'main'` may be the event model. Fix:
   `warnings.filterwarnings("ignore", message=r"CoxHazard\(", category=ConvergenceWarning)`, and
   word the comment from the message, without the cause. Or probe which model warns.

3. **Should-fix: a stale pointer in `balance-reading`.** It says "no weight was cut by the fit's
   limit on weights, which the next cell describes". The next cell is now `overlap`. The floor is
   described in `caps-reading`. Fix: point to the floor check below, or name `caps`.

4. **Should-fix: the prose states refusals and statuses that `check` does not pin.**
   (a) The negative-control sentence. The refusal is real (`validation/refute.py:1315`, "absorbing
   indicator process that keeps the risk sets") but untested. Pin a `refute(...,
   tests=("negative_control_outcome",), negative_control_outcome=...)` on `contrast_fit` and match
   that text. (b) "`missingness` and `tipping_gamma` checks are not available for these fits".
   The ledger shows `unavailable` for both fits (probe), but nothing asserts it. Pin it for
   `assessment` and `team_assessment`. (c) `_check_sensitivity` matches only
   `"simulated_confounding"`. The page quotes the reason, so match `"has no outcome"` as well
   (message from `_simulated_confounding_longitudinal.py:83`, which matches the page).

5. **Should-fix: an overlap claim with no printed value.** "Both groups spread over the same range"
   reads the figure alone. The `overlap` cell prints the AUC and the mean chance, not the range.
   Remediation 15's "share below the limit" is also absent from this cell. The page leans on
   `share_truncated` from earlier, which covers followers only, while the figure draws every
   patient. Fix: print each group's smallest and largest predicted chance of an offer, plus the
   share of the cumulative product under 0.01.

6. **Nit: the hazard label reason is paraphrased wrongly.** The page says "no study covers it on
   this grid". The actual reason is "No registered study covers this configuration … differing on
   options (survival_model='hazard' and targeting='one_step')". Fix: "no study covers the hazard
   fit with one-step correction".

7. **Nit: the DR-TMLE sentence in the `estimate-reading` dropdown.** `survival.md:916-921` gives
   the condition that the wrong side must still order people correctly, and the setting: a hazard
   fit, two-level treatment, one event type. "With flexible models fitted out of fold" is not the
   source's condition, because its study used logistic models. Fix: keep the linked page's
   condition, or say only "under conditions the linked section gives".

8. **Nit: brittle exact-digit pins.** Examples: `round(gap, 4) == 0.0003` (true value 0.000321),
   `sorted(outcome.round(2)) == [1.28, 1.30]`, `round(loose_estimate.psi, 4) == -0.1317`. The
   narration check already ties prose decimals to printed output. Fix: use `approx(..., abs=` one
   last-digit unit`)` or relations (gap `< 0.001`, slopes `> 1.2`, `|Δ| < 0.001`, which is already
   there).

9. **Nit: readability.** In `restricted`, `lambda days: days[0] - days[1]` sits beside
   `[days.name for days in per_plan]`, so one name has two meanings. The `str.startswith` lookup of
   exact-fit names is opaque. "Cox" is unexplained in a reader comment. `refutation-heading` and
   the `refute` comment repeat the same `contrast_fit` sentence. `balance-heading` does not
   mention the added overlap figure.

## Verified correct

- Slope reading (1 ideal, <1 too spread, >1 too compressed).
- Penalty cause and witness: C=1e6 gives 0.98/0.97, Δ 0.0002. Every `readmitted_30=1` row is
  readmitted, which is pinned.
- Kish = n/κ with raw kurtosis (`inference/sparse.py:13,17`), so normal totals give 100/3. The
  "heavier tails, no handful carries it" reading is fair at κ≈3.7.
- Grid vs exact restricted mean. The grid counts at the next check (`survival.md:145`). It adds
  5.28 and 7.47 days, more to "not offered", so the gain shrinks from 9.94 to 7.75. Pinned.
- "The one-step hazard fit cannot fall; iterative can" (`survival.md:666-695`). The isotonic
  description and `isotonic_moves` = 0 are both right.
- Ratio label reason: "G14 licenses no derived estimate".
- Restricted-mean labels. Grid: G14 licenses none. Exact: beyond the studied event band, and that
  study had two causes. The page's summary is fair.
- `refute-reading` scope. The study row has `nodes={2}`, so "fewer checks" holds. The per-program
  differences match the evidence strings and are pinned.
- Replay refusal sentence and negative-control sentence match the code.
- Few-cluster sentence and pins: floor 4, t from 3, threshold 40; 2 teams refuse the SE, 3 read
  experimental.
- `max_weight` is `1/cumulative` on followers (`validation/longitudinal.py:772`), so 0.233 is
  right.
- The assessment comment matches the ledger: deferred rows all run under Go deeper.
- Dropdown fixed. `evalue` prints only the lines its reading uses.
- Go deeper order matches remediation 5. `REFIT_CELLS` matches the derived set, and the fast test
  passes.
- Seeds and `n_jobs=1` (the `Runtime` default for the exact fit) are fine.

Minor omission: `team-estimate` does not print the cluster count that P2 listed, but "teams: 100"
prints in `team-data`.

**Verdict: fix finding 1 (gate) and 2–5, then merge.**
