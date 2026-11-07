# X91 plan review 2 (rev 2, commit 482d514)

**Verdict: amend then implement.** PR-A can start once N1 is written into the plan. N2 holds up
only the PR-C design note. No blocker remains.

Counts: blocker 0, major 2, minor 5, nit 1.

Reviewer: Opus, the same adversarial reviewer as rev 1, 2026-11-07. Code read at cleverly-tmle
`fd2bfb5e`. Sources were checked against `X91-sources.md`; no paper was fetched.

## Closure of the rev 1 findings

| rev 1 finding | closed? | evidence |
| --- | --- | --- |
| B1 witness blind on the TMLE engines | yes | 4.4 moves the laws to `tests/discrete_law_point_survival.py` and `tests/discrete_law_competing.py`. Every engine is checked against both the g-formula and the Gateaux derivative. The witness is now at the curve level. Mutations (ii) and (iii) must fail the Gateaux check. The IPW point gap stays. The discrete laws already make censoring and the split depend on $(W, A, L)$ (`discrete_law_point_survival.py:52-75`), so the witness can be nonzero |
| B2 separable functional | yes | Plan 7 matches source eq (8) of arXiv v3 (sources §3). The $Y$ hazard is conditional on $D_{s+1}=0$ at $a_Y$, and the $D$ survival product includes interval $s+1$ at $a_D$. Algebra: $h_Y(1-\lambda_D)=\lambda_j$ and $(1-h_Y)(1-\lambda_D)=1-\lambda_j-\lambda_D$, so the reduction holds. The $\lambda_j$-for-$h_Y$ mutation is added |
| M1 fold contradicts the two factors | partly | The container, fit rows, `Mechanism` fields and Opus sizing are right. The reader table misses row-copying, row-hashing and row-deduplicating readers (N1) |
| M2 IPW block | yes | 4.2 Inference and 4.4 mutation (iv) |
| M3 control cannot fail | yes | 4.5 adds three cells, with bias and power computed in the design test |
| M4 refusal inventory | yes | The 4.3 table includes the E-value refusal. Variable importance is left to the implementation, with a test either way. That is acceptable |
| M5 replay not a law on the support | deferred correctly, but the list of requirements is self-contradictory (N2) | plan 6 |
| M6 docs list | yes | 4.6 covers the notebook cells and the slow test, `references.md`, `longitudinal-tmle.md:1653,2487`, the two refusal tests, and the removal of X56 with its links |
| m1 to m8, n1, n2 | yes | Plan 12. m6 introduced the new issue N3 |

## Verified new or changed claims

| claim | verdict |
| --- | --- |
| Young et al.: identification (20) to (22), g-formula (23), IPW (24) and (25), order $C,D,Y,L$ | matches sources §2 |
| Stensrud et al. 2022 numbering: estimand (5), identification (8) in §5.2, censoring form (10) in §5.4, $\Delta1$ and $\Delta2$ | matches sources §3. Citing the arXiv v3 numbers until the JASA text is checked is correct |
| Wang et al. is not a separable-effects paper; fix the citations at `hard-stop-review.md:137-138`, the roadmap and `references.md` | matches sources §5. Correct to do it in PR-A |
| Part E refused: no source gives an EIF, and the TMLE would update covariate density factors under two arms | matches sources §4 ("future work") and §5. A finite partition does not supply that EIF. The refusal is correct |
| Part D is a natural extension | agreed. The target is a smooth functional of finitely many conditional hazards at two arms, the hazard EIF components are known, and the chain rule through $h_Y$ gives the rest. The Gateaux check and the cross-arm witness are planned |
| Part F: Díaz (2019) drift weights come from univariate regressions on estimated indices, so the linear-remainder pattern applies; audit first | agreed (sources §6a, Theorem 1, eqs 7 and 8). The plan has a nonzero witness under a misspecified index and a non-H1 study cell. See N5 |
| Section 9: PR-A runs in parallel with X90 and P1 PR-c | true. The shared files are listed and a merge-from-main step is added |

## Findings

### N1. major: the reader table misses the readers that copy, hash or deduplicate rows; without `followed` they merge C exits with D exits

Evidence: after the transform, a unit that left by censoring and a unit that left by an eliminated
cause at the same node have the same `uncensored`, `event` and `outcome`. Only `followed` tells them
apart, and the $C$ factor's target differs between them. Readers that build rows from the container
without `followed`:
- `longitudinal/frequency.py:150-160`: the frequency-weighted bootstrap collapses identical rows
  into distinct rows using `outcome`, `baseline`, `treatment`, `uncensored`, `weights`, the
  time-varying blocks and `event`. It would fuse the two units, so the replicate's $C$ factor
  differs from a materialized refit. That breaks the module's own contract (:9-10).
- `longitudinal/estimator.py:6045-6055`: the provenance `data_fingerprint` hashes `uncensored`
  only. Two different datasets and eliminations get one fingerprint, which also feeds cache keys.
- `data.py:2460` (`subset`), `with_events`, `with_treatment`, and `panel.py:895-905` (the long
  export, which writes the composite as censoring) must carry or refuse `followed` and
  `eliminated`.
- `pooled_hazards.py:207` is the pooled censoring target. The table's "pooled censoring" row
  should name this line.

Remediation:
- State the rule that every `LongitudinalData` method that copies, slices, hashes or deduplicates
  rows carries `followed` and `eliminated`.
- Add these lines to the reader table.
- Add tests: the frequency-weighted bootstrap replicate equals the materialized refit on an
  eliminated fit with C and D exits that share a covariate pattern; the fingerprint differs
  between the C-exit and D-exit versions of a dataset.
- Make the 4.3 "targeted bootstrap" test cover the frequency path explicitly.

### N2. major (gates PR-C): the design-note requirements cannot all hold; "coarsening at random holds" is false under a partial redraw

Evidence: plan 6 requires redrawing "a later censoring indicator only on rows whose history
changed, so coarsening at random holds in the replayed law and zero strength reproduces the
original estimate exactly". The replayed censoring is then the true mechanism on unchanged rows and
the fitted mechanism $\hat g_C$ on changed rows. Whether a row changed is a flip, and a flip depends
on the latent $U$. On a binary node the flip is not recoverable from the replayed history $A'$. So,
given the replayed history, censoring depends on $U$ unless $\hat g_C=g_C$. Coarsening at random
then holds only up to the censoring-model error. A coupled redraw of every row, with $V$ uniform
conditional on the observed indicator under $\hat g_C$, gives the exact zero-strength identity, but
it has the same defect. Exact CAR (a full redraw from the fitted law) loses the exact
zero-strength identity. The plan also writes "draw the latent $U$ per person-node". The shipped
contract has one standard-normal latent per unit, shared by every node
(`_simulated_confounding_longitudinal.py:3-5`). The coupling variable is a separate uniform.

Remediation: the note chooses one of the two options and states its reading.
- Exact zero-strength identity, with CAR up to $\hat g_C - g_C$. Add a calibration caveat and a
  control whose censoring model is correct.
- Exact CAR, with the zero-strength cell as the anchor in place of the original estimate.

Name the coupling uniform $V_{ik}$ separately from the per-unit latent $U_i$. Rewrite the CAR
mutation to match the chosen option.

### N3. minor: bounding each factor separately is new estimator behaviour and breaks the no-D reduction

Plan 4.2 Options says "`node_bounds` and `g_bounds` bound the product as today and each factor
separately". Today `g_bounds` bound only the running cumulative product (`sequential.py:457-470`).
A per-node factor clip changes that product whenever it binds. The reduction "no eliminated event
⇒ equals the total-effect fit (rtol 1e-12)" in 4.4 then fails. In the iterated-mean path
`node_bounds` bound the outcome (`sequential.py:473-477`), not a mechanism. Bound the cumulative
product as today, report the two factors in diagnostics only, and drop `node_bounds` from this
bullet.

### N4. minor: name collision and mixed coding

- The new matrix `followed` collides with `RegimenMasks.followed` and
  `LongitudinalData.followed_through`, which mean following the regimen (`data.py:2770,2853,3657`).
  Rename it, for example to `retained`.
- Plan 4.2 indexes `uncensored[:, t]`, but the container's node $t$ is column `t-1`.
- Plan 4.1 writes positivity as $P(C_{k+1}=0, D_{k+1}=0)>0$ in Young's coding (C=0 is uncensored),
  while 4.2 uses the library's coding ($C_t=1$ retained). Use the library's coding throughout.

### N5. minor: part F's likely outcome is not stated

The audit table records that a known $g_A$ is not H2 when another mechanism is estimated
(LINEAR-REMAINDER-AUDIT §1, the randomized missing-outcome row). With $\hat g_R$ estimated, a trial
is therefore not an H2 case for Díaz (2019) either. The audit may well leave intervals only under a
known censoring mechanism or an H1 law. Say in plan 8 that PR-F may ship as points with a
withholding status. State what it then offers beyond hazard `LTMLE`: point consistency when either
nuisance is consistent.

### N6. minor: the replay refusal text on an eliminated fit is wrong

4.3 lets `simulated_confounding` refuse an eliminated fit through the censoring stop. That stop's
text cites treatment flips breaking coarsening at random at censoring nodes
(`_simulated_confounding_longitudinal.py:60-67`). On an eliminated `TimeToEvent` fit with no real
censoring, that text is false. Add an eliminated-fit refusal with its own text in PR-A.

### n1. nit

Plan 2 and section 3 still say part A reaches "every longitudinal engine". 4.3 refuses the plasmode
and `refute` paths, which are not engines, so this is fine. Keep the wording consistent with 4.3.

## Checks with no finding

- **Theory, part A:** the estimand, identification, order, two-factor fit rows, influence curve
  and remainder are correct.
- **Part D:** the functional, its reduction and the natural-extension verdict are correct.
- **Part E:** the refusal is correct.
- **Sources:** the locators agree with the read.
- **Scope:** no quality-for-time trade.
- **Tests:** every vanishing term in parts A and D has a witness or a mutation.
- **Studies:** sizes are flagged for the design review, and the DR cells can fail.
- **Section 9:** safe.
