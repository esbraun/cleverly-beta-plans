# X32 plan review (repeated-outcome curves, X32a)

Reviewer: plan-review subagent, 2026-10-12. Plan read: `X32-plan.md` revision 1. Code read at
`cleverly-tmle` `287a1fb` (branch `claude/project-thread-hk5ncx` = `origin/main`). X4 read at
`origin/x4` `8b9ba86`; X14 at `origin/x14` `baaa2d3`. Two claims were checked by running code in a
scratch directory under the clone's `.venv` (findings 9 and 10). No repository file was changed.

## Verdict

**Amend, then implement.** The architecture is sound. A horizon of a non-absorbing outcome is the
shipped end-of-study estimand on the truncated panel. The seed change, the history insertion and
the `reports_curve` sweep are the right design. The split into X32a and X32b is sound. The
linear-remainder screen agrees: not exposed.

The evidence section and the sweep need changes before phase B starts:

- The exact law, as written, makes censoring at $t$ depend on $Y_t$. Under the plan's own node
  order this is missing not at random (finding 1).
- The law cannot be realised as an exact fast-tier sample at $T = 3$ (finding 2).
- The MSM pairing compares raw `ltmleMSM` coefficients. The repository already records that this
  compares two different estimands (finding 3).
- The calibration cells claim "correctly specified" GLM mechanisms that the law as described does
  not have (finding 4).
- The sweep misses four sites that would print wrong labels on a repeated fit (finding 5).
- One declared mutation cannot fail, which I verified by running it. The provenance defect claim is
  half wrong, also verified. So its planned witness cannot fail either (findings 9 and 10).

Count: 1 BLOCKER, 5 HIGH, 10 MEDIUM, 8 LOW, and 5 DECISION items.

## Answers to the review questions

| question | answer | finding |
| --- | --- | --- |
| 1. Is W1 bit for bit? | Yes for binary $Y$ and for continuous $Y$ with declared `q_bounds`, in sample and cross-fitted, if three sites are handled: the covariate screen, the pooled family and scaler, and refusal asymmetry at nodes $> h$. The learner switch keys on `time == horizon` (`sequential.py:1623-1624`), so that [A] item is answered. The outer split reads only `n`, the seed and the clusters (`estimator.py:3580-3601`). The cumulative mechanism prefix at $t$ reads only nodes $\le t$ (`sequential.py:333-360`) | 7 |
| 2. Is the sweep complete? | No. It misses 4 result-visible sites and 3 wording sites, and one test caller | 5, 20 |
| 3. Is it statistically valid? | Identification, history, per-horizon inference, the band, clusters, weights and known mechanisms are valid by reduction. The MSM over $(d, h)$ cells is valid as a stacked estimating equation. It needs no Petersen gate. The law's censoring line is wrong | 1, 3 |
| 4. Is the evidence design sound? | Not yet. See the law, the calibration specification, the multiplicity, the equivalent mutant, and the negative controls at $h = 1$ | 1, 2, 4, 6, 9, 13, 14 |
| 5. Are the split and the hooks sound? | The split is sound. The required keyword forces a signature change, not a refusal. X4's `SDR` subclasses `LTMLE` and shares `fit`, so a better hook exists | 8 |
| 6. API, refusals and docs | `outcome_kind` contradicts the documented shape rule, and its default mislabels end-of-study outcomes. `LongitudinalDesign` does not exist | 11, 17, 19 |
| 7. Is the provenance defect real? | Half. Event times **are** fingerprinted, through the `nan` pattern of `treatment` and `uncensored`. A swap of the competing cause is **not** | 10 |

## Findings

### 1. BLOCKER: the exact law makes $C_t$ depend on $Y_t$, which is missing not at random

**Evidence.** Plan 3.1: "$L_{t+1}$ depends on $Y_t$ and $A_t$; censoring depends on $Y_t$ and
$L_t$." Plan 1.3 fixes the node order $\ldots, A_t, C_t, Y_t$, and $Y_t$ is observed only when
$C_t = 1$. The shipped censoring design at node $t$ is `history_design(t, include_current=True)`,
which is $H_t$ plus $A_1, \ldots, A_t$ (`data.py:1635-1713`). It holds no $Y_t$, which is correct.
A law whose $C_t$ depends on $Y_t$ is not identified by the g-formula. Every enumerated truth, the
W2 Gateaux check and every C-cell would then measure a different functional from the one the
estimator targets.

**Remedy.** Rewrite the bullet: "$C_t$ depends on $(W, L_t, Y_{t-1}, A_t)$; $C_{t+1}$ depends on
$Y_t$ through $H_{t+1}$." Add a design-test assertion that each $C_t$ table is a function of
$(H_t, A_t)$ only. Keep a nonzero dependence of $C_t$ on $Y_{t-1}$, because that dependence is
the censoring-side witness for the history insertion (finding 13).

### 2. HIGH: the $T = 3$ exact law cannot be realised as an exact sample in the fast tier

**Evidence.** The house exact laws realise $P$ with an integer-count sample. Every conditional is
a multiple of 1/4 (`tests/discrete_law_survival.py:208-218`), so $N$ grows as $4^{k}$ in the
number $k$ of random binary nodes on a path. The plan's law has $W, L_1, A_1, C_1, Y_1, L_2, A_2,
C_2, Y_2, L_3, A_3, C_3, Y_3$, which is 13 nodes. That gives $N$ near $4^{13} \approx 6.7 \times
10^7$ rows. The survival law has 8 nodes and stops at the absorbing event. W2's "oracle nuisances
on the exact law" needs that sample.

**Remedy.** Use two laws. The first is an exact-sample law at $T = 2$ with no $L_1$, which has 8
random nodes, as the survival law has. It has a return from $Y_1 = 1$ to $Y_2 = 0$, $A_2$ and $C_2$
that depend on $Y_1$, and the 0.05 absorbing gap at $h = 2$. That law is enough for W2, M1, M3 and
the leak mutation of finding 13. The second is a $T = 3$ law used only for sampling, whose truths
come from enumerating the cell probabilities, with no realising sample. Record the support size
and $N$ in the design test.

### 3. HIGH: the MSM pairing compares raw `ltmleMSM` coefficients, which are a different estimand

**Evidence.** Plan 3.4 and 3.5 ("primary MSM (paired with `ltmleMSM`)", logistic working model)
and 1.3 ("This is R `ltmleMSM` ... (Petersen et al. 2014)"). The technical reference says this:
"Coefficient parity with R `ltmleMSM` is not an acceptance check. That package uses a
quasibinomial working-model projection. `cleverly` declares an outcome-scale weighted
least-squares projection" (`docs/technical-reference/msm-projections.md:330-332`). The registered
`longitudinal-msm` study gives the same reason for not comparing raw coefficients
(`tests/canonical/ltmle_msm/README.md`). The shipped module cites Neugebauer and van der Laan
(2007) and Orellana, Rotnitzky and Robins (2010) for the projection (`msm.py:9-20`), not the
`ltmleMSM` estimator.

The [A] gate is also misframed: "read Petersen et al. (2014); if it does not admit a
non-absorbing $Y(t)$, `msm=` refuses (R8)". The projection over a fixed set of $(d, h)$ cells
already ships on survival fits, with cells pooled across horizons in lockstep (`msm.py:652-735`).
On a repeated fit only the seed of each cell changes. The coefficient is a smooth function of a
fixed number of per-cell means. Its curve is a fixed linear map of the stacked per-cell curves.
That is a fixed-dimension stack plus a stacked estimating equation, which are two standard steps
of the Eligibility table. No source records the step as open, so the extension qualifies under the
generous rule whatever Petersen says about $Y(t)$.

**Remedy.**

- Delete the Petersen gate and R8. Record the MSM step in the 1.4 table as "fixed-dimension
  stack + stacked estimating equation over the shipped per-cell reduction".
- Pair the MSM cells as `tests/canonical/ltmle_msm` does. R fits each $(d, h)$ cell with
  `ltmle()` on the prefix, and the runner applies the declared projection to the estimates and
  their joint influence curves. Use the identity link for the paired cell, which is the in-sample
  link the registry covers (`msm-projections.md:346-348`).
- If a logit cell is wanted, make it a property cell with an enumerated truth, not a paired one.
- Petersen (2014) is already cited (`references.md:1476`), which answers that [A] item.

### 4. HIGH: C1 claims "correctly specified" main-terms GLM mechanisms that the law does not have

**Evidence.** Plan 3.5 C1: "estimated mechanisms (main-terms GLM, correctly specified on the
law)". Two problems follow.

- A conditional table on the quarter grid over 3 to 5 binary parents is generally outside the
  main-terms logistic family. Unless the sampler's $g$ and $c$ are *built* as main-terms
  logistics, C1 is a cell in which both nuisances are wrong.
- Even with logistic data-generating conditionals, the sequential regressions at nodes before
  the horizon are iterated expectations. Those are not main-terms logistic. So the outcome side
  is misspecified at nodes $t < h$ in every C-cell that uses `QuasiBinomialGLM`. That is a DR
  cell, and it is fine for consistency. But estimated $g$ with a wrong $\bar Q$ makes the IC
  variance conservative. That moves the SE ratio, which is the rule each C-cell is gated on.

The sibling study shows this. `canonical-ltmle-survival` needed `CALIBRATION_REPLICATES = 9_600`
after a pilot read the horizon-2 SE ratio near 0.95 (`tests/studies/ltmle_survival_properties.py:74-78`).

**Remedy.**

- Build the sampler's treatment and censoring conditionals as main-terms logistics on the declared
  parents. Assert that in the design test.
- State which outcome regressions are misspecified in each C-cell.
- Compute the expected SE ratio of each C-cell at the declared $n$ in the design test, by a pilot
  on the enumerated law, as the survival study did. Size $R$ from that, not from the brief's
  perfect-calibration table.
- If a cell needs exact calibration, use saturated regressions on the $T = 2$ law, or known
  mechanisms.

### 5. HIGH: the `reports_curve` sweep misses four result-visible sites

**Evidence and remedy, site by site.**

| site | what goes wrong on a repeated fit | remedy |
| --- | --- | --- |
| `estimator.py:745-756`, `LongitudinalConfig.describe` | it branches on `len(self.outcome_names) > 1`. Plan 2.4 sets `outcome_names = repeated_names`, so `summary()` prints "outcome: survival, event indicator at Y1, Y2, Y3" | add an `outcome_kind` field to `LongitudinalConfig` (the record of what the fit did, per its own comment at :677-679) and branch on it |
| `validation/longitudinal.py:542` and the `LongitudinalDiagnostics.survival` field (`:172`, used at `:181`) | a seventh `is_survival` read, beyond the "six" of plan 2.4. With `survival=False` the stage frame drops its `horizon` column. Rows of one regimen and node at different horizons then become indistinguishable | pass `reports_curve`, and rename the field to what it means (`horizon_indexed`) |
| `estimator.py:1890`, `curve()` | the level head is `_level_head(survival=True, ...)`, hard-coded. A repeated fit's level rows would be named `risk_regimen[...]` | compose the head from the fit's outcome kind. Make W6 or W-curve assert the `estimand` column |
| `estimator.py:1223`, `ratio()` | `if kind == "or" and not survival: refuse_odds_ratio(family)`. This guard is "absorbing", not "horizon". If it is swept to `reports_curve`, an odds ratio of two *continuous* repeated means is no longer refused | keep this guard on `is_survival`, and add a refusal test for `kind="or"` on a continuous repeated fit |

Plan 2.4's [A] step ("grep `is_survival` again; classify every hit") is the right control. The
plan should list these four now, and classify `estimator.py:1219` (survival-view wording) too.

### 6. HIGH: the gated study carries about 45 SE-ratio verdicts and plans a repeat on a red

**Evidence.** C1, C3, C5 and C6 each report 9 estimands, and C7 reports the rule plan's cells.
That is about 45 SE-ratio verdicts. Each is sized to pass with probability at least 0.90 to 0.95
under perfect calibration. If they were independent, the chance that all pass is near
$0.95^{45} \approx 0.10$. They are correlated, but even then a red is likely. Plan 3.5 reads a
red "by the brief's rules ... declared before the repeat", which implies a second 8-to-12
CPU-hour run. The brief's 2026-10-08 rule says to declare the reading *before the run*.

**Remedy.**

- In the design test, compute the expected number of finite-sample reds and the family-wise pass
  probability under the expected (not perfect) calibration of finding 4.
- In the declaration commit, declare the three-condition reading of the brief: the interval
  contains 1, coverage is consistent with 0.95, and the diagnosis finds no defect. A finite-sample
  red then publishes under `reporting` with an owner, with no repeat.
- Also consider gating the SE ratio only on a declared primary subset per family and reporting the
  rest. Do this before the run, never after it.

### 7. MEDIUM: W1 is bit for bit only under conditions that the contract does not state

**Evidence.**

- **Covariate screen.** In the reference fit, $Y_s$ sits in block $L_{s+1}$. That block passes
  `check_covariates` on its present rows (`data.py:1035-1045`), which drops a constant column and
  the later of two duplicated columns. The plan inserts $Y_s$ into `covariate_history` directly,
  with no screen. A $Y_1$ that is all zero among the uncensored rows, or that duplicates an
  $L_2$ column, breaks the identity.
- **Family and scaler.** The repeated container resolves one family over the pooled nodes, and
  `_scaler` reads the pooled values. The reference reads $Y_h$ alone (`estimator.py:3489-3503`,
  `validate.py:374-407`). For continuous $Y$ with `q_bounds=None` the bounds differ, which the plan
  covers by testing only declared `q_bounds`. But contract 1.3 states the identity without that
  condition.
- **Refusal asymmetry.** `preflight_mechanism_support`, `preflight_known_mechanisms`,
  `_refuse_unidentified_regimens` and `fit_mechanism` scan nodes 1 to $T$
  (`sequential.py:748`, `828`, `1003`, `1113`). A positivity or support failure at a node after
  $h$ refuses every horizon on the repeated fit, while the truncated fit succeeds.
- **Array widths.** `RegimenFit.cumulative`, `cumulative_unbounded`, `node_ratio` and
  `assignment` are `(n, T)` on the repeated fit and `(n, h)` on the reference. The comparison must
  slice them.
- **Compositions.** Section 2.5 claims clusters, weights, held treatment, known mechanisms, policy
  nodes and MTP plans "by per-horizon reduction". W1 exercises only static and rule plans.

**Remedy.**

- Restate the contract: "bit for bit for binary $Y$, and for continuous $Y$ with declared
  `q_bounds`, when the covariate screen drops no $Y_s$".
- Decide the screen. My recommendation is to screen the covariate copy of each $Y_s$ with the
  block it joins, keeping the outcome column whole, so that the identity holds without a condition.
- Document the refusal asymmetry as accepted. One mechanism fit needs every node, and a user can
  pass `horizons=` but not truncate nodes.
- Parametrize W1 over every composition that 2.5 claims: clusters (in sample and 5 folds),
  weights, held treatment, known treatment and censoring, a policy node, an MTP node, and the
  saturated MSM.

### 8. MEDIUM: the required `horizon` keyword forces a signature change, not the R7 refusal

**Evidence.** Plan 1.5. On `origin/x4`, `SDR` is an `LTMLE` subclass with `_estimator = "sdr"`
(`git show origin/x4:src/cleverly/longitudinal/estimator.py`, lines 4035 and 2398). It runs
through `LTMLE.fit` and `_run_recursion` and adds its own `_fit_key(..., data.is_survival)` reads
(lines 2431, 2448, 2499). A merge would update `seed_carried(..., horizon=cell.horizon)` to make
the `TypeError` go away. After that, `SDR` would fit a repeated container with no refusal, and its
fits would be keyed without a horizon. X19's `IPSI` is planned as a sibling class "following X4's
pattern" (`X19-plan.md:506, 524`). X14 (`origin/x14`) adds `survival_model="hazard"` and
`isotonic`. Those refuse a non-survival container by `is_survival` (`hazard.py:1302-1308`), which
is fail-closed with survival wording.

**Remedy.** Keep the required keyword, and add a hook that cannot be satisfied by a signature
edit.

- X32a adds a fast test that enumerates `LTMLE` and every subclass, recursively through
  `__subclasses__()`, and fits a small repeated container with each. Each must either match the
  W1 reduction at every horizon, or raise the R7 refusal before any learner.
- Put R7 in `LTMLE.fit`, keyed on the estimator kind that X4 introduces, through a getattr with
  the default `"tmle"` until X4 merges.
- This test turns red automatically when X4 or X19 merges without R7, whichever merges first.
- Name X14 in R-2 and in the coordinator note.

### 9. MEDIUM: M5 is an equivalent mutant and cannot fail (verified)

**Evidence.** The seed's terminal mask is not load-bearing. The node-$h$ regression fits on
`masks.following(h)` (uncensored through $h$), and the clever covariate is zero off `trained_on`
(`sequential.py:1603-1605`, `1795-1801`). The IC adds `clever * (pseudo_outcome - targeted)`
(`sequential.py:2004-2007`), so a seed value on a row censored at $h$ is never read. I
monkeypatched `seed_carried` to mask with `uncensored_through(T - 1)` on a censored end-of-study
fit (`make_longitudinal(n=600, seed=3)`, 42 rows censored at $T$). Every estimate and every
influence curve came back bit-identical.

**Remedy.** Drop M5. Replace it with a load-bearing mask mutation:

- the node-$h$ fit mask reads `uncensored_through(h - 1)`, so rows censored at $h$ enter the
  regression with a filled $Y_h$. This fails W1 and W2;
- or the container presence rule accepts $Y_t$ on rows censored at $t$ (R4).

Record in the plan that the seed mask is cosmetic, as the existing end-of-study seed's mask is.

### 10. MEDIUM: the provenance claim is half wrong, and W9 as planned cannot fail (verified)

**Evidence.** Plan 2.1 says that "two survival panels that differ only in event times share a data
fingerprint". That is false. After an event, the unit's later treatment is `nan`
(`data.py:1059-1081`, only at-risk rows are filled), and with censoring its `uncensored` entries are `False`
(`data.py:2219`). Both arrays are fingerprinted (`estimator.py:3524-3534`). I moved one
unit's event from node 2 to node 1 and the fingerprints differed. What the fingerprint does not
see is **which cause** fired: `cause_event` is not fingerprinted, and `outcome = failed[:, -1]` is
all-cause. I swapped one unit's cause, with the same node and the same all-cause pattern, on a
two-cause panel, and the fingerprints were identical.

**Remedy.** Restate the defect as "the competing cause is not fingerprinted". Add `cause_event`
(and `repeated`) to the digest. Adding `event` is harmless but not needed. Replace W9's event-time
witness, which passes on `main` today, with the cause-swap witness and the $Y_1$ witness, and show
that each fails on `main` before the fix. No committed artifact or test pins a digest literal: the
only readers compare two runs (`test_parallel_invariance.py:158`, `test_split_plan.py:1288`,
`test_study_protocol.py:191`). So no `provenance-revisions.md` row is needed, which answers that
[A] item.

### 11. MEDIUM (DECISION D1): `outcome_kind` contradicts the documented shape rule, and its default mislabels end-of-study fits

**Evidence.** The `from_frame` docstring (`data.py:296-305`) and its code comment
(`data.py:421-423`) say the parameter is "read off the shape rather than from a further keyword
... a flag saying which would be a second place for them to disagree". Plan 2.2 adds exactly such
a flag to three signatures. R1 and R2 are the "disagree" cases. The default value `"absorbing"` is
also wrong for a single end-of-study column, which is not absorbing.

**Remedy.** Choose one of these, and rewrite the docstring rationale either way:

- (a) a declaration type, `outcome=Repeated(["Y1", "Y2", "Y3"])`. It keeps the shape rule, adds no
  keyword to `from_frame`, `LTMLE.fit` or `LongitudinalTreatment`, and makes R1 and R2
  unrepresentable;
- (b) keep a keyword, but take values `None` (read off the shape), `"event"` and `"repeated"`.

My recommendation is (a).

### 12. MEDIUM: X32a should not rest on Kim et al. (2021), whose published version was not read

**Evidence.** Plan section 0 states that the published version was not read. The brief says to
cite the DOI version with locators someone read. Contract 1.3 says that each horizon is "Kim
Theorem 3.1 at $t = h$ with the tilt replaced by the plan, and Bang and Robins (2005) / van der
Laan and Gruber (2012)".

**Remedy.** In the 1.4 record, name the shipped end-of-study LTMLE as the base for X32a: van der
Laan and Gruber (2012) and Bang and Robins (2005), with the locators `references.md` already
holds. Each step is then an identity or a stack. Cite Kim only as context in X32a, with arXiv v3
labelled as a preprint, or leave Kim to X32b after a DOI read.

### 13. MEDIUM: the mutation set misses three load-bearing components

**Evidence and remedy.**

- **Off-by-one leak.** `covariate_history(t)` includes $Y_t$. That puts the current outcome into
  the node-$t$ regression and post-treatment data into $g_t$ and $c_t$. This is the likeliest
  insertion bug. Add M8; it must fail W2 and W4. The $T = 2$ law of finding 2 must make the leak
  move the limit by a declared gap.
- **Pooled scaler.** W1 continuous uses declared `q_bounds`, so `_scaler` reading pooled
  `observed_outcomes()` has no witness. Add a fit with `q_bounds=None` in which $Y_1$'s range
  exceeds $Y_T$'s. The mutation "the scaler reads $Y_T$ only" must clip and move $\psi_{d,1}$.
- **MSM support.** `msm._check_support` reads pooled values. Add a logit-link MSM on a continuous
  repeated outcome with $Y_1$ outside $[0, 1]$ and $Y_T$ inside. It must refuse, and the mutation
  that reads $Y_T$ only must accept it.
- **M3's gap.** "Dropping $Y_{t-1}$ moves the oracle sequential regression by 0.02" is the wrong
  quantity. M3 removes $Y$ from *both* nuisances. The design test must compute the limit of the
  mutated estimator (g-formula ignoring $Y_{t-1}$) and require a declared gap. W2's oracle
  nuisances bypass the design, so M3 can fail only the saturated-learner branch of W2 and W1.

### 14. MEDIUM: W2's EIF must be a Gateaux derivative of the functional, not the reduction

**Evidence.** Plan 3.1: "the exact per-horizon EIF (by the end-of-study EIF on the truncated
law)". The house oracles take the EIF as a complex-step Gateaux derivative of a closed-form
functional of the cell probabilities, "derived from the functional alone ... nothing the library
supplies" (`tests/unit/test_influence_gateaux_survival.py:1-10`, `tests/discrete_law_survival.py:348-369`).
An EIF built by applying the end-of-study formula to the truncated law inherits the reduction that
W1 is meant to test.

**Remedy.** Write $E[Y_h^d]$ as the g-formula of the repeated law's cell probabilities, and take
its complex-step derivative. Compute the truth separately from the structural law by enumerating
counterfactuals, and assert that the two agree.

### 15. MEDIUM: a stale reader of `data.outcome` (a copy of $Y_T$) fails silently

**Evidence.** Plan 2.1 keeps `outcome = repeated[:, -1]` so that `n` (`data.py:1174-1176`) and
other readers stay valid. Every reader that the sweep misses, and every reader that X4, X14 or X19
adds, then reads $Y_T$ on a repeated fit with no error. The current readers are
`sequential.py:1338`, `estimator.py:3502`, `estimator.py:3527` and `msm.py:501`.

**Remedy.** Add a fast witness in the style of `test_the_fill_cannot_reach_the_estimate`
(`data.py:1508-1511`). Replace `outcome` on a repeated container with a permutation of itself and
refit. Every estimate and curve must be bit-identical. If any fit reads it, the test is red.

### 16. MEDIUM: the negative controls and the continuous variant need tightening

**Evidence.**

- At $h = 1$ the absorbing reading equals the truth ($\max_{s \le 1} Y_s = Y_1$). N1 cells at
  $h = 1$ cannot fail, but they are listed as "must fail".
- C6's "bounded Gaussian" $Y_t$ has no enumerated truth, while 3.5 says "Truths come from ... by
  enumeration, not simulation".

**Remedy.** Restrict N1 to $h \ge 2$, and compute N1's and N2's power from the mutated estimators'
exact limits (finding 13). Give the continuous variant a finite non-binary support, such as three
values per node, fitted as `gaussian`. Then the truths are still enumerated.

### 17. LOW: `LongitudinalDesign` does not exist

**Evidence.** The design class is `LongitudinalTreatment` (`study.py:669`), with `_outcome_roles`
at `:816` and `_check_prepared` at `:831`. `CausalStudy` routing already matches `ey_regimen[`
and `ate_regimen[` prefixes (`study.py:3517-3518`) and reads `parameter_index` horizons
(`:3573-3588`). So repeated names flow through, as W10 will show.

**Remedy.** Rename the class in 2.2 and W10.

### 18. LOW: where $Y_s$ sits beside $L_{s+1}$ is a convention, not identification

**Evidence.** $Y_s$ and $L_{s+1}$ both enter $H_{s+1}$ with no intervention between them. Their
column order changes no g-formula. Plan Q3 cites Kim Section 2 and `ltmle` column order as if the
order mattered. M4 "must fail W1" is unreliable: a column permutation under an IRLS GLM can agree
to $10^{-12}$.

**Remedy.** Keep the convention and pin it with W4 only. Say in the docs that the order is a
naming convention. Also state the dropout semantics: $Y_t$ and $L_{t+1}$ are observed together
(Kim's $R_{t+1}$). A unit lost after $Y_t$ and before $L_{t+1}$ must be coded $C_t = 0$.

### 19. LOW: the docs list misses five sources

**Evidence and remedy.** Add these:

- the `data.py` module docstring (lines 1-50: "a sequence is a survival outcome");
- the `history_frame` docstring ("The outcome is not in it", `data.py:1537-1550`);
- the `from_frame` and `LTMLE.fit` `outcome` parameter text;
- the `LongitudinalTreatment` docstring;
- `fit_regimen`'s docstring ("On an end-of-study fit it is `T`").

The user-guide example also needs data. No public generator makes a repeated outcome
(`datasets/longitudinal.py` has `make_longitudinal`, `_weighted`, `_survival` and `_competing`).
Either add `make_longitudinal_repeated` with numpydoc, tests and a truth function, or inline a
small simulation in the guide.

### 20. LOW: event-specific wording reaches a repeated fit, and one test caller is not listed

**Evidence.**

- The `constant_node_plugin` reason and bootstrap note (`_inference_status.py:293-318`) say "no
  follower ... had the event".
- `_warn_parameter_statuses` ends "every regimen's followers at risk have an event"
  (`estimator.py:2546-2547`).
- The MSM pinned-cell refusal says "such as a node with no event" (`msm.py:677-683`).
- A repeated binary $Y_1$ that is all zero among followers triggers all three.
- `tests/unit/test_cross_fitted_longitudinal_msm.py:449` calls `seed_carried(data, scaler)`.

**Remedy.** Make the wording outcome-neutral ("hold one value, 0 or 1"). Add the test caller to
the B2 list.

### 21. LOW: the roadmap edits collide with X19's planned F8 edit

**Evidence.** `X19-plan.md` 6.11 adds a new main-grid row "X32" at priority 1.16. If X32a merges
first, that edit would re-add a delivered row.

**Remedy.** Add to the G3 coordinator note: X19's F8 edit points to X32b and adds no X32 row. Its
F2 and F4 truncation sentences stay.

### 22. LOW: the bootstrap could be licensed through the reduction

**Evidence.** Today `bootstrap_design_kind` returns the **licensed** `"end_of_study/in_sample"`
for a repeated binary in-sample fit (`estimator.py:3655-3670`), so W11 is load-bearing and must
land with the container. A repeated fit's per-horizon replicate is, by W1, the licensed
end-of-study replicate on the truncated panel.

**Remedy.** No change is required. The plan's choice (diagnostic only) is conservative. Record in
2.5 why the reduction was not used to license it, or license it per horizon and say the joint
bootstrap band is not licensed.

### 23. LOW: two small accuracy fixes

- 1.5 says "fails with `TypeError` at import-free call time". It fails at call time.
- 2.3 [A], "confirm the learner switch keys on `time == horizon`", is already confirmed
  (`sequential.py:1623-1624`). Record it as answered.

### 24. LOW: the runner-parity and registration lists are incomplete

**Evidence.** A new R runner falls under `tests/unit/test_canonical_runner_parity.py`, which reads
every runner as executed. Its reference hash is gated by
`test_method_evidence.py::test_the_manifest_hashes_every_published_result`.

**Remedy.** Add both to D1 so that the runner sources `study_harness.R` from the start.

## DECISION items

| id | question | options | recommendation |
| --- | --- | --- | --- |
| D1 | the declaration surface (finding 11) | (a) `Repeated([...])` declaration type; (b) keyword with values `None`, `"event"`, `"repeated"`; (c) the plan's `outcome_kind="absorbing"` default | **(a)**. It keeps the documented shape rule and adds no keyword to three signatures |
| D2 | the exact-law design (finding 2) | one $T = 3$ exact law; or a $T = 2$ exact-sample law plus a $T = 3$ enumeration-only sampler | **two laws**. Only $T = 2$ fits an exact fast-tier sample |
| D3 | the MSM evidence (finding 3) | the plan's raw `ltmleMSM` pairing with an R8 Petersen gate; or `ltmle_msm`-style projected joint per-cell `ltmle` curves under the identity link, with no gate | **the second**. Raw coefficients are a different estimand by the repository's own record, and the extension is a stack |
| D4 | gating and the reading of a red (finding 6) | gate about 45 SE-ratio verdicts and repeat on a red; or declare the brief's three-condition reading before the first run, optionally gating a declared primary subset | **the second**, with family-wise probabilities in the design test |
| D5 | the split (plan Q1) | X32a now and X32b later; or one PR after X4 and X19 | **concur with the split**. Add the subclass-enumeration hook of finding 8, so that the split cannot leave a silent path open |

## Linear-remainder screen (applied independently)

| question | answer |
| --- | --- |
| Does any regression or mechanism fit on an estimated index? | No. Node regressions use `outcome_design`, which is the history plus the arms of policy nodes (`sequential.py:1512-1565`). Mechanisms use `history_design`. A rule reading $Y_{t-1}$ is a declared function of observed data. The MTP numerator reads the fitted mechanism exactly as shipped (screened under X12). The pooled scaler is a range, not an index, and it is refused under cross-fitting without `q_bounds` (`estimator.py:3554-3578`) |
| Is the cited remainder a product? | Yes. Per horizon it is the shipped end-of-study sum over nodes of products of the outcome-regression error and the cumulative mechanism error. The stack and the MSM projection are fixed linear maps of it |
| Where is the interval published? | Per $(d, h)$ under the shipped statuses. The band is formed only where those supply inference (`estimator.py:3447-3487`) |
| Does a cell see the term? | Not needed, because there is no exposure |

Verdict: **not exposed**, which agrees with plan 2.6.
