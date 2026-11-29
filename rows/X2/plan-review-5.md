# X2 plan review 5 (rev 5)

**Verdict: amend then implement.** The findings are minors and nits only, so under
`guide/process.md` "Repeating a review" the loop ends once they are fixed, with no further review.

Plans commit read: `355b2ac9` (`rows/X2/plan.md` rev 5), with the diff `5ef3b7a6..355b2ac9` and
review 4's remediation table. Code read: cleverly-tmle `305c37ce3`. This is a narrow repeat
review: it checks each fix and only the text the fixes touched.

Counts: **0 blockers, 0 majors, 5 minors, 2 nits.**

New scripts, each run from the cleverly-tmle checkout with `.venv/bin/python`:

- `rows/X2/checks/r5rev_fayu.py`: the rev-5 Fay rule on T8's witnesses, and the pattern at small
  weights.
- `rows/X2/checks/r5rev_t13w.py`: T13(b)'s seed search, unweighted and with survey weights.

Reruns: `r4rev_fayround.py`, `r4rev_t13.py 300 none`, `r4rev_t13.py 300 0.01` and
`r4rev_repeats.py` reproduce review 4's numbers.

## Review-4 findings: are the fixes right?

| finding | status | note |
| --- | --- | --- |
| F1 one df for floor, reference and tier | fixed, with follow-ups | 3.3 defines `estimate_df(rw, rows)`: the structural df over the groups holding the curve's non-zero rows, capped, and $\nu_{\rm eff}$ for the bootstrap. 3.4 sets `reference_df` from it, and `_with_dependence` reads it. 1.1 checks it in the preflight, over the design and over each declared baseline stratum, before any learner. That is possible because the stratum masses are read before any learner (`_strata.py` module docstring). The stamping backstop gives `replicate_refit_floor_plugin`. The bootstrap gap of review 4 ($\nu_{\rm eff}=11.5$ at df 15, $R=50$) is closed, because the preflight now reads $\nu_{\rm eff}$ too. Follow-ups: the backstop's T19 witness reaches the preflight instead (G1); the new status's registration is incomplete (G2); the cap's group count for `"other"` and for JKn without `strata=` is unstated (G5) |
| F2 Fay rounding | fixed, with one follow-up | $\lvert w_r-t\,w\rvert\le\frac u2(1+t)$ is the right bound: with $\lvert e_w\rvert,\lvert e_r\rvert\le u/2$, $w_r-t\,w=e_r-t\,e_w$. `r5rev_fayu.py` gives **unadjusted** for median 500 rounded to the integer ($u=1$), median 5,000 at two decimals ($u=0.01$), median 50 at the integer, and an unrounded float file (no $u$, `1e-9` relative). It gives **adjusted** for the one PSU scaled by 0.6. T8's witnesses and its ratio-tolerance mutation hold (`r4rev_fayround.py`: the median-500 integer file misses by $1.0\times10^{-2}$ on the ratio). Follow-up: the claim that rounding cannot flip the $m>1$ pattern fails for weights within a few rounding units (G3) |
| F3 T13 witness | fixed | (a) At $\pm0.95\,\tau_j$ on an ATE, $t_0=0.95\tau$, so there is no warning. At $\pm1.05\,\tau_j$, $t_0=1.05\tau>1.01\tau$, so it warns. The signed-sum mutation and the $\mathrm{sd}(\mathrm{IC}_{\text{ate}})$ mutation both warn at $\pm0.95$, because $\mathrm{sd}(\mathrm{IC}_1-\mathrm{IC}_0)<\mathrm{sd}_1+\mathrm{sd}_0$ for columns of comparable size. (b) `r4rev_t13.py 300 0.01` gives 4 of 300 seeds with opposite signs, and `r5rev_t13w.py` shows every hit **converged**. So the converged-only rule does not skip the witness. `step_bound=0.01` passes `check_step_bound` for the logistic iterative fluctuation (`_score.py:276-`). See G7 on the seed |
| F4 order | fixed, with one follow-up | Under `"refit"`, the 1.2 rows for `cross_fit`, `n_bootstrap` and `policy_weighted` run at construction, and the route skips its `n_bootstrap` check and the longitudinal both-replace check. The split checks sit behind the `cross_fit` row: `r4rev_repeats.py` still raises `MethodConfigurationError` for `cross_fit=False, repeats=2`. DR-TMLE is refused through `method != "tmle"` in the route-gated configuration function (`tmle.py:1668`, `_JACKKNIFE_ENGINES` `:1643-1651`), so it is a valid witness for "gate on `cluster_variance` alone". So is the non-parametric learner (the data function, `:1735-1745`). The `REPLICATE_DF_FLOOR + 1` passing case gives JK1 df equal to the floor, which passes either floor value. Follow-up: `cross_fit` defaults to `True` (`tmle.py:1507`), so every T19 case must set it off (G4) |
| F5 | fixed | 1.1 says that the configuration function skips `jackknife_family_refusal` under `"refit"` and that `_refit_floor_refusal` replaces it. 3.3 caps `degf=` by the positive-weight groups minus 1 (see G5 on which groups it counts). 2.2 defines $\lambda$ as the gradient in the column means: for the `rr` log curve, $t_0=\bar\epsilon_1/\psi_1-\bar\epsilon_0/\psi_0$, which is right |

## Checks with no finding

- **The order paragraph against the code.** The family call and the `n_bootstrap` check sit at
  `tmle.py:1687-1700`, after the construction checks, inside `_jackknife_configuration_refusal`.
  The function runs at construction (`:1816`) and again in the preflight (`:3382-3383`). The
  plan's skip and its 1.2-rows-first order are both implementable there.
- **The floor values against T19.** At floor 31, the 32-PSU design passes at df 31, and the
  6-PSU stratum (df 5) refuses. At floor 15, both cases behave the same way.
- **Withheld status precedence.** `precedent_status` (`_inference_status.py:1380-1412`) puts a
  withheld status ahead of a shown one, in the order of `STATUS_RECORDS`. So a derived estimate
  that reads a floor-withheld estimate is withheld too, provided G2's registration is made.
- **`refit_withheld`** (`cluster_jackknife.py:551-575`). The replicate refits run under
  `"linearized"`, so a refit estimate never takes the floor status. The reused flag needs no
  change.

## New findings

### G1. minor: T19's subset-domain witness reaches the preflight, not the backstop, and the support tier contradicts "(L)-only"

Evidence.

- `CausalData.subset` re-derives the cluster codes over the kept rows
  (`causal_data.py:1610-1654`), and 3.2 carries `replicates.subset(idx)`.
- So a fit on a subset of 6 of 32 PSUs is a design of 6 groups. `_refit_floor_refusal`
  computes `estimate_df` "over the whole design" at JK1 df 5 and refuses before any learner.
- T19's "a subset-domain estimate on 6 of 32 PSUs takes `replicate_refit_floor_plugin` with no
  interval" therefore fails as written. Point `TMLE` has no other domain estimate (`tmle.py`
  has none).
- An estimate on point `TMLE` whose curve is zero on whole PSUs, outside a declared stratum, is
  contrived. One example is an ATT under a declared mechanism with $g=0$ on most PSUs. So the
  backstop has no stated reachable witness, and the mutation "drop the backstop" is untested.
- 3.4's `_with_dependence` reads "the fit's smallest `estimate_df`". It is a fit-level key. If
  the backstop fires, the (R) fit is therefore keyed `"replicate_below_floor"`, and the plan's
  next sentence says that tier is "(L)-only there".

Remediation.

- In T19, expect the subset fit to refuse in the preflight with the design floor text at df 5.
- Test the backstop at the stamping function (`refit_estimates`), on a hand-built estimate whose
  curve is zero outside 6 of 32 groups. Add the mutation "drop the backstop".
- Have `_with_dependence` read the smallest `estimate_df` over the estimates that supply
  inference.

### G2. minor: the registration of `replicate_refit_floor_plugin` is incomplete

Evidence.

- 3.4 says that `replicate_refit_plugin` joins `InferenceStatus` and `PARAMETER_STATUSES`. For
  the floor status it gives only a reason, and says that the registry test "pins the two lists".
- The backstop withholds one estimate while the others keep their intervals, so this must be a
  parameter status. Otherwise `inference_status` (`results.py:148-153`) raises "declare
  different inference statuses" on a contrast of it with an ordinary estimate, and
  `reported_status` (`:205-208`) raises on the fit.
- `tests/unit/test_inference_status_registry.py:42-60` pins a written `PRECEDENCE` tuple and the
  rows of the `inference.md` "Inference status" table. Section 7 still says "the new status",
  in the singular.

Remediation.

- State that the floor status joins `InferenceStatus`, `PARAMETER_STATUSES` and
  `STATUS_RECORDS`, as a withheld record placed next to `replicate_refit_plugin`, with roadmap
  F28 as its reopen.
- State that it also joins the test's `PRECEDENCE` tuple and the `inference.md` table, and make
  section 7 name both statuses.

### G3. minor: integer rounding flips the Fay $m>1$ pattern when weights are within a few rounding units

Evidence.

- 3.1 says that "a value within the match of $\rho$ lies below 1 and one within it of $2-\rho$
  lies above it". For an up-weighted row, $w_r\ge(2-\rho)w-\frac u2(3-\rho)$, which exceeds $w$
  only when $w>\frac u2(3-\rho)/(1-\rho)$. That is $2.5u$ at $\rho=0.5$.
- Below that, an unadjusted up-weighted row can round to $w_r=w$, so $m=1$ and the row is read
  as down-weighted. For example $w^*=0.6$ gives $w=1$ and $w_r=\mathrm{round}(0.9)=1$.
- `r5rev_fayu.py`, on integer weights with $\rho=0.5$ and 32 PSUs:
  - The file reads **unadjusted** in all three cases below.
  - The rows of 8 of 32 PSUs split the $m>1$ pattern at median 5.
  - 31 of 32 split at median 2.
  - None split at median 500.
- Fay is not zero-deleting, so the split check does not run. The split groups inflate the df,
  which is the anti-conservative direction (as N10).
- Agency weights are rarely this small, so this is minor.

Remediation. Either:

- classify each replicate weight by the $t$ it matches, rather than by $m>1$, and read a weight
  that matches both, or neither, as adjusted; or
- read a file as adjusted (so it needs `id=` and `degf=`) when some positive $w\le\frac
  u2(3-\rho)/(1-\rho)$.

Add a T8 witness at median 5, rounded to the integer.

### G4. minor: T19's cases must set `cross_fit=False`

Evidence.

- `TMLE` and `DRTMLE` default to `cross_fit=True` (`tmle.py:1507`; `DRTMLE` inherits it).
- Under 1.1's *Order*, the 1.2 `cross_fit` row runs first at construction. So the
  non-parametric-learner, DR-TMLE, EP, continuous-treatment and floor cases, built with
  defaults, all meet the `cross_fit` text.
- Under the mutation "gate on `cluster_variance` alone", those cases are still refused by the
  `cross_fit` row. The mutation is then caught only if the test asserts the specific
  construction text, not merely a refusal.

Remediation.

- Write `cross_fit=False` (`CrossFitting(enabled=False)` on the method wrappers) into every
  T19 case except the `cross_fit` one.
- Assert each case's own text, so that the `cross_fit` text cannot satisfy it.

### G5. minor: the groups-minus-1 cap must count the groups holding `rows`, or a small stratum passes the floor under `"other"` and JKn without `strata=`

Evidence.

- For `"other"`, and for JKn or bootstrap without `strata=`, the structural df is the declared
  `degf=`, a design-level number (3.3's table).
- For a declared stratum on 6 PSUs under `type="other", degf=40`, the only part of
  `estimate_df` that can fall below the floor is the cap "the positive-weight groups minus 1".
- 3.3 states the cap without saying whose groups. 1.1's "the structural df over the groups
  holding the estimate's rows, capped by `degf=` and by the positive-weight groups minus 1"
  reads either way.
- If the implementer counts the design's groups, the stratum preflight passes at 40, and the
  6-PSU refit shows an interval.

Remediation.

- Say that the cap counts the positive-weight groups holding `rows`.
- Add to T19 a `type="other", degf=40` design on 32 PSUs whose declared stratum holds 6 PSUs:
  it refuses, naming the stratum.

### G6. nit: stale texts after F1

- The 1.2 floor row still reads "whose resolved design df is below `REPLICATE_DF_FLOOR`". It
  should read "whose design, or a declared baseline stratum, has `estimate_df` below".
- The `cluster_variance="jackknife"` row's "needs a design df of at least {floor}" should name
  the strata too.

### G7. nit: T13(b)'s seed is not recorded

- T13 says that the seed was "found at plan-writing time", but the plan records no seed, and rev
  5 added no script.
- The 4 of 300 comes from an unweighted `solve_fluctuation` call (`r4rev_t13.py`).
  `r5rev_t13w.py` with PSU-level survey weights also finds 4 of 300 (seeds 42, 110, 176 and 217,
  all converged), but they are different seeds from the unweighted 3, 135, 140 and 162.
- So the fixture must search on its own BRR frame. Say "searched once when the test is written,
  and recorded in the fixture".

## Remediation (plan rev 6, 2026-11-29)

| finding | outcome | sections changed | reason for any rejection |
| --- | --- | --- | --- |
| G1 | adopted | 1.1 (the backstop's scope; a `subset` fit meets the preflight); 3.4 `_with_dependence` (the smallest `estimate_df` over the estimates that supply inference); T19 (the subset fit refuses in the preflight at df 5; the backstop is tested at `refit_estimates` on a hand-built estimate, with the mutation "drop the backstop") | none |
| G2 | adopted | 3.4 (the floor status is a parameter status; both new statuses join `InferenceStatus`, `PARAMETER_STATUSES`, `STATUS_RECORDS`, the `PRECEDENCE` tuple and the table rows the registry test pins, with F28 as their reopen); 7 (names both statuses) | none |
| G3 | adopted (first option) | 3.1 `fay_adjusted` (each weight is classified by the $t$ it matches; matching both or neither makes the file adjusted; the pattern is "matches $2-\rho$", not $m>1$); T8 (a median-5 integer witness, with the $m>1$ mutation) | none |
| G4 | adopted | T19 (`cross_fit=False` in every case but the `cross_fit` one; each case asserts its own text) | none |
| G5 | adopted | 1.1 and 3.3 (the cap counts the positive-weight groups holding `rows`); T19 (a `type="other", degf=40` stratum on 6 of 32 PSUs refuses, with the mutation "count the design's groups") | none |
| G6 | adopted | 1.2 (the floor row and the jackknife-beside-replicates text name the design and the declared strata) | none |
| G7 | adopted | T13(b) (the seed is searched once on the test's own BRR frame and recorded in the fixture; cites `r4rev_t13.py` and `r5rev_t13w.py`) | none |
