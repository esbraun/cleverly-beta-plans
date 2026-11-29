# X80 plan review 2 (rev 2, narrow repeat)

**Verdict: amend then implement.**

Read: plans `rows/X80/plan.md` rev 2 at **d638e65e**, with `rows/X80/plan-review.md` (its
remediation table), `rows/X80/sources.md` and `git diff ea385c05 d638e65e -- rows/X80/plan.md`.
Code at cleverly-tmle 197a7f5. Only the sections the remediation touched are reviewed.

Counts: **0 blocker, 2 major, 4 minor, 1 nit.**

Scratch script cited (not committed):
`/tmp/claude-0/-home-user/54870a4c-5759-5a57-bd6f-2f8a5fef02f3/scratchpad/review/x80_d2.py`.

## Review-1 findings

| # | finding | rev 2 | note |
| --- | --- | --- | --- |
| 1 | blocker: path weight drops future policy mass | **resolved** in the rule | 2.2's $\tilde w_{r,k} = m_{r,k}/B_r(\tilde c_{r,k}) \prod_{s>k} q_{r,s}$ reduces to `q_r(u) * inverse[:, k, u]` on an untouched cell, because $\prod_{s\le k} e_{r,s}(u) = m_{r,k}/(gG)_k(u)$. This matches `_enumerate_paths` (`branch = mass * at[:, code]`, `hazard.py:2369`; `q[owner, :, u] = mass`, `:2418`) and `path_weight` (`:763-771`). The recomputation route is sound: `counterfactual_policy_density` reads only the code columns before `time` (`regimen.py:1287-1288`), so full slot codes give the same density. 3b and the "future mass dropped" mutation are added. The Properties sentence and check 2 contradict the rule, see new finding 1 |
| 2 | major: hazard RegimenFit carries no trim record | resolved | `_cell_fits` (`hazard.py:4245-4300`) gets the trimmed `hazard_clever` and a per-regimen implied cumulative, and `_share_trimmed` gets a hazard branch (`validation/longitudinal.py:760-766, 858`). One attachment detail, new finding 3 |
| 3 | major: support scope claims an unstudied cell | resolved | per-horizon cross-fitted cell added; known policy gated in every cell; G65 names static and known-policy regimens; rule regimens experimental. See new finding 4 on what the policy cell can show |
| 4 | major: red-cell reading fixed in advance | resolved in form | D1 to D3 are declared, with outcomes. D2's arithmetic (halves under $1/n$, doubles under a nonzero limit) is right. D2 is underpowered and the suspect branch has no exit, see new finding 2 |
| 5 | minor: counterfactual-only cap | resolved | check 4's no-op is now "no factor at any arm or slot above $Q$". 2.3 argues the status and the interval. A test of the counterfactual-only cap is added. The "discrete laws only" claim holds: `ratio_trim` must lie strictly inside (0, 1) (`ratio_trim.py:79`), and the type-7 quantile equals the maximum only when the top entries tie |
| 6 | minor: sweep and assessment claims | resolved | verified: `bootstrap_note` text (`_inference_status.py:750-753`), the band filter on `supplies_inference` (`estimator.py:2246-2249, 8486-8499`), the `_ratio_trim_curve` branch after `hazard_replay` (`:12770-12779`), and both precedent tests (`test_longitudinal_repeats.py:1108`, `test_longitudinal_ratio_trim.py:474`) |
| 7 | minor: docs list incomplete | resolved | every page now listed; lines verified (`longitudinal-estimators.md:337`, `architecture-invariants.md:747-752`, `validation-grid.md:178`, `longitudinal-tmle.md:2191, 2230-2232`, `scope-and-refusals.md:213, 237`, `references.md:1746-1747`) |
| 8 | minor: policy flag from the owner regimen, 0/0 | resolved | matches the shipped `_trimmed_cumulative` (`sequential.py:498-516`). `implied_cumulative`'s `touched & positive` fallback (`ratio_trim.py:140-143`) gives the same zero weight as the plan's "$\tilde w = 0$ where $m = 0$" |
| 9 | minor: study numbers, share, replicates | resolved | numbers recomputed below |
| 10 | minor: source statements | resolved; **partial rejection upheld** | Review 1 was wrong. `X91-sources.md` section 1 is Stitelman and van der Laan (2010), Int J Biostat 6(1) Art. 21, not Moore and van der Laan. `rows/X80/sources.md` ("Versions read" #1; section 1) read Moore and van der Laan (2009), J Biopharm Stat 19(6), in PMC2895464, with Section 4.1, (11)-(12) and (15)-(16). The plan's locator is the one that was read. The order note ($\bar G(t-)$, event first) matches that read |
| 11 | minor: separable argument and code | resolved | `_refusal.py:78` does require a roadmap id for `IMPLEMENTATION_GAP`; the IPSI precedent fits. Nit on the raise site, new finding 7 |
| 12 | minor: Q2 reasons | resolved | |
| 13 | nit: line citations | resolved; **rejection upheld** | at 197a7f5, `hazard.py:1721` is `at_risk, events = event_indicators(data)` and `:1722` is `inverse = np.stack(...)`. Review 1 was wrong |
| 14 | nit: name the R-d1 pin | resolved | `test_hazard_refusals.py:197` |

### Study numbers, recomputed

```text
$ cd /home/user/cleverly-tmle && .venv/bin/python -c "from tests.studies import repeated_sizing as s; from tests.studies.evidence.registry import Margins; m=Margins(); ..."
margin 0.25 confidence_level 0.99 alpha 0.05
bias 0.05 R 1000 cell 0.99991 family12 0.99893
bias 0.08 R 1000 cell 0.99745 family12 0.96977
control gap 1.5 R=400 1.0 R=1000 1.0
FAMILY_WISE_PASS 0.95 PROPERTY_STEP 200
```

(The full command loops `bias_equivalent_probability(m, b, R)` over b in {0, 0.05, 0.08, 0.1} and
R in {400, 1000, 1600}, and prints `p**12` and `bias_discriminated_probability(m, 1.5, R)`.) These
match the plan: 0.9999 and 0.9989 at 0.05 SD, 0.9974 and 0.970 at 0.08 SD, and power 1.0 for a
1.5 SD control at R = 400. The count of 12 gated positives (8 `trim_point` plus 4 untrimmed
W-blind) and the 16 fits per replicate (4 of them cross-fitted) agree with the cell list. The
plan's "99% level" is the registry's `confidence_level`, not `alpha`. No finding.

### Newly cited file:line

All verified except the ones in new finding 7: `hazard.py:22-29, 45-47, 49-52, 1235-1237,
2336-2340, 2369, 2418, 2447-2454, 4440-4446, 4505-4508`; `sequential.py:447-466, 498-516,
518-536`; `separable.py:41-44, 324`; `_refusal.py:78`; `methods.py:229-234, 775`;
`estimator.py:4232-4237, 4601-4606, 7960-7966`; `_inference_status.py:727-743`;
`ratio_trim.py:33-35, 146-193, 196`; `inference.md:318`.

## New findings

### 1. major: the observed-slot identity and check 2 contradict the corrected slot weight

2.2 "Properties" says: "At the observed arm or slot, $\tilde w_{r,k}$ equals the shipped
iterated-mean trimmed weight $\pi_{\mathrm{cum}}/\mathrm{bound}(\pi_{\mathrm{cum}}/\tilde R_k)$".
Check 2 asks for the same identity "on the path engine, … at the observed slot", at
$10^{-15}$. On a slot, the corrected weight carries the future factor. At the observed slot
$u = \bar A$:

$$\tilde w_{r,k}(\bar A) = \frac{\pi_{\mathrm{cum},k}}{B_r(\tilde c_{r,k})}
\prod_{s>k} q_{r,s}(A_s \mid \bar A_{s-1}, W),$$

which differs from the iterated-mean weight by that product. Example: check 3b's design (static
node 1, policy $q(1)=0.7$ at node 2), node $k = 1$, a unit with $A_2 = 1$. The slot weight is 0.7
times the iterated-mean weight. The identity holds for the **prefix-class sum**, the quantity
`path_weight` returns (`hazard.py:763-771`). $\tilde c_{r,k}$ depends only on the prefix, and the
future densities of one owner's slots sum to one for every unit (`_enumerate_paths` drops a branch
only when it is zero for every unit, `hazard.py:2369-2374`), so

$$\sum_{u:\,\bar u_k = \bar A_k} \tilde w_{r,k}(u) = \pi_{\mathrm{cum},k}/B_r(\tilde c_{r,k}).$$

As written, a correct implementation fails check 2 on the path engine. An implementer who makes
check 2 pass drops the future mass, which is review 1's blocker, and then fails 3b. Two
acceptance checks cannot both pass.

Remediation: in 2.2 Properties and check 2, state the path-engine identity for the trimmed
`path_weight()` (the prefix-class sum, which is `hazard_clever` on the path engine), not for
the observed slot's own weight. Keep "at the observed arm" for the baseline design. Add to 3b
that the trimmed `path_weight()` equals the iterated-mean weight of the same plan at $10^{-15}$
while a single slot's weight does not.

### 2. major: D2 is underpowered at 400 draws, and the defect-suspect branch has no exit

A positive cell is red at R = 1,000 once $|\hat b| > 0.25 - 2.576/\sqrt{1000} = 0.17$ SD. Suppose
a cell is red from a pure $1/n$ bias, with true value $b$ at $n$ and $b/2$ at $4n$. D2 then gives
the finite-sample reading ("99% interval at $4n$ below $b$ and containing $b/2$") with this
probability:

```text
$ .venv/bin/python /tmp/claude-0/-home-user/54870a4c-5759-5a57-bd6f-2f8a5fef02f3/scratchpad/review/x80_d2.py
smallest red |b| at R=1000: 0.1685
draws=400 b=0.17: P(finite-sample reading | 1/n bias)=0.186  P(finite-sample reading | nonzero limit)=1.14e-09
draws=400 b=0.2: P(finite-sample reading | 1/n bias)=0.277  ...
draws=400 b=0.25: P(finite-sample reading | 1/n bias)=0.465  ...
draws=400 b=0.3: P(finite-sample reading | 1/n bias)=0.659  ...
draws=1600 b=0.17: P(finite-sample reading | 1/n bias)=0.790  P(...| nonzero limit)=3.43e-21
draws=2400 b=0.17: P(finite-sample reading | 1/n bias)=0.939  P(...| nonzero limit)=5.51e-28
draws=2400 b=0.2: P(finite-sample reading | 1/n bias)=0.985  ...
```

(The script treats the run's value as exact. Its own SE at R = 1,000 is 0.032, which lowers these
figures a little.) So a marginally red cell from a genuine finite-sample bias reads "inconclusive
→ defect suspect" 50 to 80% of the time. The plan says what follows from a defect (fix, witness,
rerun) and from a finite-sample reading. It says nothing about a suspect for which D1 is green and
no defect is found, so the row has no declared end in its most likely red case. At 2,400 draws the
false finite-sample reading under a nonzero limit stays below $10^{-27}$, so more draws cost no
safety.

Remediation: size D2's draws in `regenerate.py` so that the finite-sample reading has probability
at least 0.9 at the smallest red value: 2,400 draws at $4n$ give 0.94 at 0.17 SD. This adds about
2 to 5 CPU-h for one red cell, from the plan's per-fit budget. Alternatively, declare the count as
a function of the observed red value. Then declare the end of a suspect with D1 green and no defect
found: the composition leaves `G65` and the row returns to plan review. An unfixed defect cannot
end as an owner row (`guide/studies.md`, "Red cells").

### 3. minor: the trim attachment must keep `node_ratio`, and must sit where every engine's fits leave

`_with_node_ratio(fit, ratio, mechanism)` (`estimator.py:4601-4606`) does `replace(fit,
node_ratio=ratio, ratio_trim=trim)`. The MTP walk and backward-pass fits already carry
`node_ratio` (`hazard.py:4300` via `_cell_fits(node_ratio=...)`; `hazard_backward.py:1630,
1661`). A call `_with_node_ratio(fit, None, mechanism)` in "the hazard block after `_run_hazard`"
would erase it. The support frame reads it for the MTP assignment column. The plan also places the
attachment after `_run_hazard`, but `_refit_bound` and the cross-fitted block call `_run_hazard`
too.

Remediation: attach with `replace(fit, ratio_trim=mechanism.ratio_trims.get(fit.regimen.label))`,
or pass `fit.node_ratio`, at `_run_hazard`'s returns and the backward pass's return. Then every
caller gets it. In check 1, assert that an MTP fit keeps its `node_ratio`.

### 4. minor: the gated policy cell cannot exercise the lower-only bound

At the default `g_bounds` (0.01, 1.0) (`methods.py:107`), the policy cell gives the same result
under the lower-only bound and under the full bound pair. On law LH with T = 3, about two-thirds
of the pooled entries are censoring-only factors $1/c_s > 1$, so $Q_{0.95} > 1 > 0.7$. A touched
cell then has $\tilde c = 0.7 c_2\cdots/Q < 1$, so the upper bound of one never binds. The note
"(gated; its touched cells take the lower-only bound)" reads as if the study tests that branch.
It tests only the bias of a policy regimen.

Remediation: say that the branch's evidence is check 3 with the bound pair (0.01, 0.9) and its
mutation. The study cell is evidence for the policy point, not for the branch.

### 5. minor: Petersen et al. is stretched in 2.3

"A trimmed weight is such a limit" calls the trimmed weight a $g_n$ that converges to a positive
$g^*$. The implied mechanism $\tilde c$ is not a conditional distribution: for a static regimen,
$\tilde c(1) = \max(gc_1, 1/Q)$, and the implied $g^*(1) + g^*(0)$ need not equal one. Petersen
et al., Section 3.3 (`sources.md` section 6), state the claim for a treatment mechanism. The
plan's own martingale argument needs only a bounded weight function, and that argument is what
carries the claim.

Remediation: cite Petersen et al. only for the point-treatment statement. Say the hazard claim
rests on the argument above it, which holds for any bounded $w(k, a, W)$. Change the docs
paragraph of section 7 to match.

### 6. minor: the study does not name its mechanism learners

The four gated untrimmed W-blind positives (double robustness) and every quadrature limit assume
correct treatment and retention models. Section 5 pins only the hazard learner. Rev 2 adds the
policy regimen to these positives.

Remediation: name the treatment and censoring learners (logistic in $W$, as the sibling's
`Logistic` in `tests/studies/_option_trim_law.py`) and pin them in the design test and in `G65`'s
learner key.

### 7. nit: citations and the raise site

- Section 0, last row: `longitudinal-tmle.md:2282-2290` is the pilot and witness text. The
  remainder $\sum_t P_0[(\tilde R_t - R_t)(Q^*_{t+1} - Q^*_t)]$ is at `:2259-2263`.
- `sequential.py:940-942` (the `RegimenFit.ratio_trim` contract) is `:942-944`.
- `resolve_separable(data, separables)` (`separable.py:324`) does not receive `ratio_trim`.
  Raise at its call site (`estimator.py:7000`), or add the parameter.

## Remediation (plan rev 3)

| finding | verdict | section changed | reason for any rejection |
| --- | --- | --- | --- |
| 1 major: observed-slot identity contradicts the slot weight | adopted | 2.2 Properties (baseline identity at the observed arm; path-engine identity for the prefix-class sum `path_weight()`), 4 check 2 and 3b | none |
| 2 major: D2 underpowered, suspect branch has no exit | adopted | 5 red-cell reading: D2 at 2,400 draws (0.94 at 0.17 SD), D3 on 400 fresh draws, declared end of a suspect with D1 green and no defect (composition leaves `G65`, row returns to plan review) | none |
| 3 minor: attachment must keep `node_ratio` | adopted | 3 (attach with `replace(..., ratio_trim=...)` at `_run_hazard`'s and the backward pass's returns), 4 check 1 | none |
| 4 minor: policy cell cannot exercise the lower-only bound | adopted | 5 Regimens | none |
| 5 minor: Petersen et al. stretched | adopted | 2.3, 7 | none |
| 6 minor: mechanism learners not named | adopted | 5 Law LH (sibling's `Logistic`, pinned in the design test and `G65`) | none |
| 7 nit: citations and raise site | adopted | 0 (`longitudinal-tmle.md:2259-2263`), 3 (`sequential.py:942-944`), 1 (raise at `estimator.py:7000`) | none |
