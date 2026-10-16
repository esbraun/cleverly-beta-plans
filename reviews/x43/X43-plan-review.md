# X43 plan review (rev 1)

Reviewer: subagent (Opus), 2026-10-16. Code read at cleverly-tmle `cc34e6b7`. Plan
`X43-plan.md` rev 1, inventory `reviews/x43/inventory.md`.

**Verdict: amend then implement.**

Counts: blocker 1, major 4, minor 9, nit 4.

The theory is right. I checked the point EIF, the exact remainder, the longitudinal Lemma-4
generalisation with dropout, and the collapsing identity numerically on K = 3 laws. All agree to
machine precision. The linear-remainder verdict holds. The defects are in the witnesses, one
study control, two API rules, and one silently opened composition.

## Scratch checks (cited below)

Scripts in `/tmp/claude-0/x43-review/` (kept because this review cites them). Interpreter
`/home/claude/cleverly-tmle/.venv/bin/python`.

`point_check.py` uses the constants of `tests/discrete_law_multi.py` (labels low, mid, high;
sorted codes high = 0, low = 1, mid = 2). It computes the tilted functional by finite sums and
its complex-step Gateaux derivative at every support point.

```text
$ python point_check.py   (exit 0)
T_a high2 low0.5: psi=0.598842 max|gateaux-eif|=3.33e-16 mech var share=0.119
T_b mid3: psi=0.539777 max|gateaux-eif|=2.22e-16 mech var share=0.119
natural: psi=0.533000 max|gateaux-eif|=2.22e-16 mech var share=0.145
allequal 2: psi=0.533000 max|gateaux-eif|=2.22e-16 mech var share=0.145
T_a high2 low0.5 min_b max_w |coef| = 0.1481
T_b mid3 min_b max_w |coef| = 0.1348
remainder (g wrong, Q wrong): lhs, closed form (-0.0005316164774618395, -0.0005316164774618829)
remainder (g right, Q wrong): (2.0816681711721685e-17, 0.0)
remainder (g wrong, Q right): (4.0126352244145014e-05, 4.0126352244076655e-05)
C6 psi K3, binary: 0.5762948815889992 0.5762948815889992
C6 max IF diff 4.440892098500626e-16
C6 unequal: psi diff 0.0023775322041041935
M2 T_a high2 low0.5 max IF change 0.3067
M2 T_b mid3 max IF change 0.5969
T_a high2 low0.5 h range 0.3333 2.1053 guaranteed (0.25, 4.0)
T_b mid3 h range 0.5 2.1429 guaranteed (0.333, 3.0)
M10 {'high': 2.0, 'low': 0.5} psi diff 0.0
M10 {'mid': 3.0} psi diff -0.05032061688311684
```

`long_check.py` and `long_check2.py` use a random two-node law: binary `W`, three-level `A1`,
dropout `C1` after `A1`, binary `L2`, three-level `A2`, dropout `C2`, binary `Y`, with
$\omega_t \in [0.85, 0.97]$. They compare the plan's 2.3 curve, with $W_t$ holding
$\delta_{A_s}/D_s$ and $1\{C_s=1\}/\omega_s$, against the Gateaux derivative.

```text
$ python long_check.py   (exit 0)
T_a,T_b: psi=0.611676 max|G-eif|=8.88e-16  drop mech -> 1.561  drop cens -> 0.423
nat: psi=0.584585 max|G-eif|=5.00e-16  drop mech -> 0.598  drop cens -> 0.254
T_a,T_a: psi=0.577551 max|G-eif|=8.88e-16  drop mech -> 1.002  drop cens -> 0.488
all-equal psi 0.5845853124604886 full-data E[Y] 0.5845853124604886
$ python long_check2.py   (exit 0; first four lines repeat the above)
T_a,T_b: P0 phi = -7.46e-17; P0 phi(no censoring factor) = -1.02e-16; SD ratio no-cens/true = 0.878
nat: P0 phi = -2.95e-17; P0 phi(no censoring factor) = -3.21e-17; SD ratio no-cens/true = 0.859
T_a,T_a: P0 phi = -1.64e-16; P0 phi(no censoring factor) = -1.44e-16; SD ratio no-cens/true = 0.853
```

`cov.log`: the coverage limit $2\Phi(1.96\,r)-1$ for an SE ratio $r$.

```text
share 0.100: SE ratio 0.949, coverage limit 0.9370
share 0.119: SE ratio 0.939, coverage limit 0.9342
share 0.200: SE ratio 0.894, coverage limit 0.9204
share 0.296: SE ratio 0.839, coverage limit 0.8999
share 0.400: SE ratio 0.775, coverage limit 0.8710
no-censoring-factor SD ratio 0.853: coverage limit 0.9054
no-censoring-factor SD ratio 0.878: coverage limit 0.9147
```

`c6.py`: the gap between a K = 3 tilt with unequal non-baseline factors `{high: c, mid: u}` and
the binary collapsed tilt `x c`, on `discrete_law_multi`.

```text
2.5 1.5 -> 0.0024    2.0 0.5 -> 0.0037    4.0 0.25 -> 0.0201    3.0 1.0 -> 0.0071
```

## Verified plan claims

| claim | verdict |
| --- | --- |
| 1.1 the categorical tilt is scale free, has K−1 parameters, and reduces to Kennedy Eq. (1) at K = 2 | verified (algebra) |
| 2.1 EIF $\frac{\delta_A}{D}(Y-m)+m-\Psi$; $\partial m/\partial g_b=\delta_b(\bar Q_b-m)/D$; the centring identity | verified: Gateaux agreement 3.3e-16 (`point_check.py`) |
| 2.1 K = 2 check against today's $\delta(\bar Q_1-\bar Q_0)(A-g)/D^2$ | verified (algebra; also $H(1)-H(0)=\delta(\bar Q_1-\bar Q_0)/D^2$) |
| 2.1 missing outcome: the tilt and the mechanism term are unchanged | verified (algebra: the extra remainder term is $E\sum_a \frac{\delta_a g_{0a}}{\hat D}\frac{\pi_{0a}-\hat\pi_a}{\hat\pi_a}(\bar Q_{0a}-\hat{\bar Q}_a)$, a product) |
| 2.2 exact remainder $E_0[(\hat m-m_0)(\hat D-D_0)/\hat D]$; zero when $\hat g=g_0$; not doubly robust | verified to 4e-17 (`point_check.py`) |
| 2.2 linear-remainder verdict "not exposed" | verified. No step regresses on a fitted index. The softmax fluctuation is a finite-dimensional submodel, and the exact remainder at the targeted pair is the same product |
| 2.3 Lemma-4 generalisation $\frac{1\{H_t=h\}}{p(h)}\frac{\delta_{A_t}}{D_t}(1\{A_t=a\}-q_t(a\mid h))$, the $W_{t-1}$ weight, the cancelled tilt factor, and the dropout factor | verified to 8.9e-16 on a censored two-node K = 3 law (`long_check.py`) |
| 2.3 remainder "each [term] carrying $(\hat\pi_t-\pi_t)$" | not exact under dropout (finding 13) |
| 3.1 item 2: score at the softmax solution equals the mechanism term, after re-evaluation at $g^*$ | verified. $\sum_a g^*_a H^*(a)=\sum_a q^*_a(\bar Q^*_a-m^*)=0$. `solve_with_mechanism` re-evaluates the score at the fluctuated pair (`targeting.py:871-879`) |
| 3.1 item 2: the alternation still converges | verified. Each step is an MLE in a submodel through the current point, and the two log-likelihood factors are separate. The coordinate-ascent argument of `targeting.py:811-817` carries over unchanged |
| 3.1 item 2: K = 2 loses nothing by keeping the logistic path | verified. At K = 2 the softmax submodel is $\operatorname{logit} g_\epsilon=\operatorname{logit} g+\epsilon(H(1)-H(0))$, the logistic submodel exactly |
| 3.1 item 2: Hessian $-\sum w\,\mathrm{Cov}_{g_\epsilon}(H)$, concave | verified (algebra) |
| 1.5 `guaranteed = (min δ/max δ, max δ/min δ)`; equals today's binary pair | verified as a bound. It is not attained on a law with g inside (0, 1) (finding 15) |
| 1.5 `IPSINodeRow` inversion $\pi_a\propto q_a/\delta_a$, $D=1/\sum_b q_b/\delta_b$ | verified (algebra) |
| C4 identity: all factors equal gives $\hat\psi=\bar Y$ and IC $Y-\bar Y$ for any learners once both scores are solved | verified (algebra); the all-equal functional equals $E[Y]$ (`long_check.py`) |
| C6 collapsing identity | verified: psi equal, IF max diff 4.4e-16 (`point_check.py`) |
| M2 (two columns only) moves the C1 IC | verified: 0.31 and 0.60 |
| 4.1 mechanism variance share ≥ 0.10 on `discrete_law_multi` | verified for T_a and T_b: 0.119 |
| Inventory and plan file:line citations | opened and verified: `incremental.py:97, :129, :169, :208, :294, :347, :359, :444, :488, :524, :608, :655`; `mechanism.py:209-223, :246-264, :339-403`; `targeting.py:787-897`; `influence.py:1912, :1991, :1992, :1998`; `_nuisance.py:593-603, :1341-1387`; `tmle.py:177, :3194-3224, :3211, :4498-4547, :1093-1108`; `_strata.py:159-187`; `builtin.py:190-205, :746, :760`; `base.py:336-338`; `ipsi.py:131-132, :191-193, :288-296`; `regimen.py:627-701, :703-732, :989-1050, :1053-1080, :1207-1213`; `estimator.py:3965-3969, :5383`; `validation/longitudinal.py:697-722`; `submodel.py:55-66, :102-122, :638-760, :1548`; docs `scope-and-refusals.md:552, :559`, `point-treatment-tmle.md:1134`, `longitudinal-tmle.md:1393-1415`, `roadmap.md:129, :622-640`. Off by a few lines: `_simulated_confounding_incremental.py` shape check is `:111`, not `:108`; the plan's "inventory 15" does not exist (nit 18) |
| Tests pinning the refusal | three of four verified (`test_ipsi_e2e.py:211-217` and the two named). `test_longitudinal_mixed_node.py:535` is not a refusal test (finding 11) |

## Findings

### 1. blocker: no fast-tier witness exercises the softmax mechanism fluctuation in the targeting pipeline, and M5 and M6 cannot fail their assigned tests

Evidence. Every point exact-law test in 4.1 (C1, C1m, C1k, C1s, C6, C7) runs at oracle or
saturated in-sample nuisances. On such a law $P_n=P_0$. The outcome score
$P_n[h(A)(Y-\bar Q_A)]$ and the mechanism score $P_n[H(A)]$ are then exactly zero at
$\epsilon=0$, because $E[H(A)\mid W]=\sum_a q_a(\bar Q_a-m)=0$. The law module says so itself:
"the targeting step's score is zero at $\epsilon = 0$" (`tests/discrete_law_multi.py`, module
docstring). So in C1:

- the softmax solver returns $\epsilon=0$, and the "mechanism score equation solved" assertion
  is trivially true;
- M5 (a one-vs-rest update) and M6 (an uncentred covariate) leave C1 unchanged. Under M6 the
  uncentred score is $P_0[h(A)\bar Q_A-m]=P_0[m(W)(E[h(A)\mid W]-1)]=0$, since
  $E[h(A)\mid W]=\sum_a\delta_a g_a/D=1$. C8 calls the solver on a given covariate, so it never
  sees the covariate builder that M6 mutates;
- the new 3-D stratification of the mechanism covariate (`stratify_columns` is 2-D only,
  `submodel.py:1548-1564`; `multiplier[:, None]` does not broadcast along R on an `(n, K, R)`
  array) and the `(n, K)` retilt are never moved by any point test.

C3 is the only estimated-nuisance witness, and it is longitudinal, where nothing is fluctuated.
The study's in-sample point cells use saturated learners, so they do not exercise the solver
either. Only the cross-fitted point cells do, and those detect a defect statistically, after the
run. The main new algorithm of the row would therefore ship with gates that pass whatever the
softmax wiring does. CLAUDE.md requires a nonzero witness for a term that vanishes at the truth.

Remediation. Add a point witness "C1t, targeted with misspecified nuisances" on
`discrete_law_multi` and its stratified and MAR variants. Use deliberately non-saturated learners,
for example a main-terms multinomial logistic $\hat g$ and a main-terms $\hat{\bar Q}$, and the
tilts T_a and T_b. Assert:

1. both score equations are solved below `tol` at the returned pair;
2. $\max|\epsilon_g|$ exceeds a declared floor, for example 1e-3, in the unstratified and
   stratified fits;
3. because $P_n=P_0$ and $P_n\varphi^*=0$ at the solution, $\hat\psi^*-\psi_0$ equals the closed
   form $E_0[(m^*-m_0)(D^*-D_0)/D^*]$ at the targeted pair to the solver tolerance, and that value
   exceeds 1e-3;
4. the rows of $g^*$ sum to one to 1e-12.

Reassign M5 and M6 to C1t and verify that each fails it by more than 1e-4. Also run C4 with the
same non-saturated learners, so the identity $\hat\psi=\bar Y$ holds only when both equations are
truly solved. In the study, add a design-test check that the cross-fitted point cells record a
nonzero median $|\epsilon_g|$, and name those cells as the softmax evidence on the page.

### 2. major: the study control `dropout_ignored` cannot show its declared failure

Evidence. Plan 5.2 declares "`dropout_ignored` (law L fitted without the censoring factor; exact
bias limit in SE units asserted above 2 at the declared $n$)". With consistent nuisances, removing
$1/\omega_s$ from $W_t$ leaves every correction term mean zero. $W_t(Z_{t+1}-m_t)$ is centred
given $(H_t,A_t,C_t=1)$. The mechanism term is centred given $H_t$. The regressions are already
fitted on uncensored rows under MAR. `long_check2.py` gives $P_0\varphi$ without the censoring
factor of −1.0e-16, −3.2e-17 and −1.4e-16 for three tilts. So the bias limit is zero, and the
design-test assertion "> 2 SE" cannot hold. What the omission changes is the variance: SD ratio
0.853 to 0.878, coverage limit 0.905 to 0.915 (`cov.log`). That is too close to 0.95 to make a
powered control at modest R. The fast-tier rule "dropping the censoring factor moves $\psi$ by
more than 0.01" (4.1) has the same flaw, because $\psi$ contains no censoring factor. X19 met the
roadmap's "dropout control" with `censoring_complete_case`: a fit to the never-dropout rows
without a censoring model, against its exact complete-case limit
(`tests/studies/longitudinal_incremental_dropout_properties.py:18-19, :182-190`).

Remediation. Replace `dropout_ignored` with the X19 complete-case design. Compute its exact
complete-case limit in the design test, and size n so that the bias is above 2 SE with pass
probability ≥ 0.90. Alternatively, keep a variance control and design law L so that the
no-censoring SD ratio gives a coverage limit below 0.90, then compute R for power. Restate the
4.1 rule as "dropping the censoring factor changes the IC by more than 1e-2 at some support point"
(M8 already tests that), or as the complete-case functional differing from $\psi$ by more than
0.01.

### 3. major: X43 silently opens incremental fits on all-categorical vector treatments, point and longitudinal

Evidence. An all-categorical vector is one categorical treatment over its observed tuples, with
`treatment_kind="discrete"` and tuple `treatment_levels` (`data/causal_data.py:293-297`; the
`"vector"` kind needs a continuous component, `:97-99`). `TMLE._refuse_vector_compositions` returns
early unless the kind is `"vector"` (`tmle.py:1717-1718`). The only guard today is
`refuse_multi_arm_tilt`. A longitudinal all-categorical vector node has kind `"categorical"`
(`longitudinal/data.py:1695-1708`). Only mixed and continuous nodes are refused
(`regimen.py:1207-1213`). Once R1 replaces the multi-arm refusal, both paths fit a joint odds tilt
over tuples. Plan 1.3 does not list this composition, and no test covers it. The tuple keys and
default names such as `"odds (1, 'a') x2"` are untested.

Remediation. Choose one of these, and record it in 1.3 and 1.4. (a) Ship it as the categorical
tilt over tuples. Add a C-test that the vector fit equals the fit on the combined categorical
column, estimate and IC to 1e-12, in the pattern of
`tests/unit/test_point_vector_treatment.py:1035-1042`. Add one node variant, and document tuple
keys. (b) Refuse it explicitly with a reason and a test. Option (a) uses only standard steps, so
I recommend it.

### 4. major: the plan's default-name rule labels a non-trivial tilt "natural course"

Evidence. Plan 1.2 says: "A mapping whose factors are all equal but not 1 is the natural course
too (scale-free); its default name is `"natural course"`." The default name is set in
`__post_init__` (`incremental.py:202-204`), before any levels are known. Unnamed levels keep
factor 1. So `Incremental({"a": 2.0, "b": 2.0})` on a three-level treatment multiplies the odds of
a and b against c by 2. That is not the natural course, but the rule names it "natural course".
The reported parameter `ey_ipsi[natural course]` would then name a different estimand. With an
`Incremental(1.0)` beside it, the fit also refuses on duplicate names.

Remediation. At construction, give `"natural course"` only when every declared factor equals 1.
Otherwise use the `"odds a x2, b x2"` form. Equivalence by scale is a property of resolved factors
only. Code that needs it (`natural_incremental_means`, a reference default) tests
`factors(levels)`, as 3.1 item 8 already says. Add a C9 or C10 case for this name.

### 5. major: the binary surface rule is untested for a mapping that names the first level

Evidence. Plan 3.1 item 1 keeps today's binary arithmetic on $g_1$ with a scalar $\delta$. C5
tests only `Incremental({level1: d})` against `Incremental(d)`. A binary mapping can also name
level 0, as `{level0: a}` or `{level0: a, level1: b}`. The binary branch must use
$\delta=b/a$ for it. An implementation that passes `factors[1]` as the binary $\delta$ and drops
`factors[0]` passes every listed test. On binary data the general branch never runs (by the
plan's dispatch), and C5's direct K-ary call does not go through the dispatch.

Remediation. Extend C5. `{level0: 0.5}` must equal `Incremental(2.0)`, and
`{level0: 2.0, level1: 4.0}` must equal `Incremental(2.0)`. Each must also equal the general
formulas called directly, to 1e-12. Do this for the point and node paths. Add a mutation, "binary
branch ignores factor 0", that fails it. Decide whether the binary branch normalises to
$(1, b/a)$ (a division, so not bit-identical to a scalar declaration) and state it.

### 6. minor: the `mechanism_term_dropped` control needs a mechanism share of at least 0.30 on law P

Evidence. The point decomposition is exact, so the SE ratio without the term is
$\sqrt{1-s}$, where $s$ is the mechanism share. Coverage falls below 0.90 only for
$s>0.296$ (`cov.log`). The 4.1 rule (≥ 0.10) gives 0.937. Law P is specified only by "every
level's mechanism coefficient nonzero", and $Y=\mu+N(0,1)$ makes a large share hard to reach.

Remediation. State in 5.1 that law P is designed so that the contrast's mechanism share is at
least 0.35, which the design test asserts. Do the same for law L's per-node share if a longitudinal
`mechanism_term_dropped` cell is added.

### 7. minor: the L primary lists `n_folds = 1` as a primary, which X19 measured as biased

Evidence. X19-progress 2026-10-13 records: "One fold is the reported family `in_sample_fit` (bias
about 0.2 SD at 4,000 to 8,000), not a primary scenario". Plan 5.2 says "`n_folds` 1 and 5 ... as
X19 S1/S2".

Remediation. Make the one-fold L fit a reported family, as X19 shipped it, or state its expected
red reading in the declaration.

### 8. minor: 1.3 promises study cells for strata and other compositions, and section 5 has none

Evidence. Plan 1.3 row 2 says "study cells where the binary study has them (section 5)". The
binary point path has a registered stratified study (`stratified-incremental-msm`,
`validation-grid.md:31`). Section 5 has no strata, `delta=`, weight or cluster cell.

Remediation. Either add a stratified cross-fitted K = 3 cell to study P, which also exercises the
stratified softmax, or restate the evidence column as "fast-tier exact laws and C1t" for those
compositions.

### 9. minor: the documentation list is incomplete

Evidence (grep of `docs/` for incremental and IPSI statements):

- `scope-and-refusals.md:551` lists the incremental estimands as `invalid_declaration` on a
  multi-arm fit. Dropping `requires_binary_treatment` makes this false.
- `scope-and-refusals.md:99` lists "`intermediate=` and a multi-valued treatment with
  `incremental=`" as `implementation_gap`. After X43 a multi-valued fit reaches the
  `API_REDIRECTION` refusal at `tmle.py:3212-3224` instead.
- `scope-and-refusals.md:459` gives the binary-only variance formula.
- `technical-reference/evidence.md:62-63, :389` is the instrument table for `ey_ipsi`, `ate_ipsi`
  and `IPSI`. CLAUDE.md routes "which instrument covers which estimand" there.
- `architecture-invariants.md:595-604` describes `IPSI`.
- `references.md:1864` and `method-evidence/index.md` need the new evidence page.
- `development/release-notes-0.1.3.md:65` is historical and stays.

Remediation. Add these pages to section 6. The plan's `:545` should be `:551`.

### 10. minor: the `intermediate=` refusal suggests a scalar declaration that R1 then refuses

Evidence. `tmle.py:3218-3222` suggests
`IPSI(regimens=[DynamicRegimen('tilt, Z=z', (Incremental(delta), z))])`. On a three-level
treatment that scalar `Incremental(delta)` meets R1.

Remediation. Generalise the alternative text to "Incremental(delta) or Incremental({level:
factor})" and add the K > 2 case to the e2e refusal test.

### 11. minor: `test_longitudinal_mixed_node.py:535` is an AST registry of level readers, not a refusal test

Evidence. Lines 520-544 define `_LEVEL_READERS`, a reviewed list of every function that indexes
`.treatment_levels[...]`. Line 535 is the entry for `refuse_multi_arm_tilt_node`.

Remediation. In C9, replace "the deleted refusal tests ... are replaced" for this file with:
remove the `refuse_multi_arm_tilt_node` entry; register the new factor resolution in
`_resolve_plan` and in `_ipsi_node_row` with a reason; and confirm that the mixed-node refusal
(`regimen.py:1207-1209`) runs before the new read.

### 12. minor: test-specification errors in 4.1

Evidence:

- Tilt `T_b = {"standard": 3.0}` and the C6 factors name `"standard"`. `discrete_law_multi`
  labels are `("low", "mid", "high")` (`tests/discrete_law_multi.py:100`), so R2 would refuse.
- The C6 nonzero gap "> 0.01" fails for moderate factors on that law: 0.0024 at (2.5, 1.5) and
  0.0037 at (2.0, 0.5). It reaches 0.0201 only at (4.0, 0.25) (`c6.log`).
- On that law, positional resolution of T_a gives the same factors as label resolution, so M10
  is caught by T_b alone (`point_check.py` M10 lines).
- C7 "g wrong, Q right ... exceeds 1e-3" needs a large g error: a 0.3 log-scale perturbation gives
  4.0e-5.

Remediation. Use the law's labels. Compute the C6 and C7 thresholds in the law module and pick
factors that meet them. Add a tilt whose positional and label resolutions differ on every key.

### 13. minor: the 2.3 remainder statement omits the dropout products

Evidence. Plan 2.3 says each per-node product carries $(\hat\pi_t-\pi_t)$. Under dropout the
remainder also has $(\hat\omega_s-\omega_s)(\hat m_t-m_t)$ products. That is Kim et al. condition 4,
recorded in X19-plan line 76. They are products, so the linear-remainder verdict stands, but the
contract text would be wrong.

Remediation. State the longitudinal rate condition as X19 does, with the $\lVert\hat\omega-\omega\rVert$
terms.

### 14. minor: `mechanism_score` is shared with DR-TMLE

Evidence. 3.1 item 2 says `mechanism_score` "gets the matching $(n,K)$ form". It is called by the
DR-TMLE paths at `targeting.py:1456` and `:2487`, which pass a binary `(n,)` mechanism.

Remediation. Add a separate `multinomial_mechanism_score`, so the DR-TMLE byte surface cannot
move. T16 does not replay any DR-TMLE study.

### 15. nit: C10 "attained" cannot hold

Evidence. On `discrete_law_multi` the realised clever covariate spans [0.333, 2.105] for T_a,
against the bound [0.25, 4.0]. The bound is reached only when g puts all its mass on one level.

Remediation. Assert that the bound holds and that it equals the binary pair at K = 2.

### 16. nit: per-node resolution in `CausalStudy`

Evidence. `_longitudinal_tilts` applies one `Incremental` to every node (`study.py:3526-3547`).
Each node owns its level set, so a mapping that names a level absent at one node meets R2 there.

Remediation. State this in 1.3 and the user guide, and add the case to C11.

### 17. nit: the `IncrementalSupport.delta` type

Evidence. Plan 1.5 types it `tuple[tuple[str, float], ...]`. Labels can be numbers or tuples.

Remediation. Type it `tuple[tuple[Hashable, float], ...]`, or state that the key is `str(label)`.

### 18. nit: citation drift

Evidence. "inventory 10, 11, 13, 15": the inventory has 13 items. The `.delta` readers are items
1, 9, 11 and 13 (grep: `_simulated_confounding_incremental.py:55`, `regimen.py:1017`,
`validation/longitudinal.py:707`, `incremental.py:333`). The shape check is
`_simulated_confounding_incremental.py:111`.

Remediation. Correct the references.

## Checks with no finding

- Theory (2.1 to 2.4) and the linear-remainder verdict: no finding beyond 13.
- Softmax fluctuation: the score identity, convergence and the K = 2 equivalence hold. The
  coordinate-ascent argument carries over.
- API: the tuple-of-pairs normalisation keeps the dataclass hashable. Label resolution by equality
  works for numeric and string labels. Scale invariance needs no canonical form. Refusing a scalar
  on K > 2 is right, because any choice of baseline would come from an arbitrary sort order.
- Simulated-confounding replay (R4): K > 2 fits are refused before the binary-only replay, because
  `treatment_family == "binary"` gates `validate_incremental_replay`
  (`_simulated_confounding_request.py:1258`).
- Linear-remainder exposure: none, so no non-H1 cell is required.

## Open questions (section 8)

1. Mapping on `delta`: agree, with findings 4, 5 and 17.
2. Refuse a scalar `delta` on K > 2: agree.
3. Binary surface by dispatch: agree, with finding 5's extra witness and finding 14.
4. No notebook in this row: agree (X68 reviews examples).
5. Point `msm=` with `incremental=` stays refused: agree. It is outside X43.
