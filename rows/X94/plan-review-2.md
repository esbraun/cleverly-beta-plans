# X94 plan review 2 (repeat review of rev 2)

**Verdict: amend then implement.**

Plans read: `rows/X94/plan.md` rev 2 (working tree, diff against `89657762`). Code read at
cleverly-tmle `305c37ce3`. Scope: whether rev 2 resolves review 1, and whether the rev 2 changes add
a blocker or a major. Unchanged material was not re-reviewed.

Counts: 0 blockers, 2 majors, 5 minors, 3 nits.

Neither major touches the study laws. Both are one-paragraph corrections to sections 2.3 and 3.6.
PR A can start once M-b is fixed. PR C's seam needs M-a.

Checks re-run here, in the venv at `/home/user/x94/.venv`, at most 2 processes, each under 5
minutes. Scripts are in `/tmp/claude-0/x94-laws/` and in this session's scratchpad (`sb_key.py`,
`sc_o.py`):

- `sa_new.py 200000 1 2.5 2.0` gives `bias=+0.2242 SD@2000=0.0486 bias/SD=+4.61`. The plan says
  +4.5. Propensity is [0.128, 0.909], with 1% and 99% quantiles 0.163 and 0.853.
- `sb.py` reproduces the truths and the rates of 5.2.
- `sb_g.txt` holds the six G ratios quoted in 5.2.
- `sc_law.py` reproduces the truths and the whole positivity budget of 5.3: mass below 0.01 is 0
  in every case, followers 0.289 / 0.304 / 0.194 / 0.205, max weight 13.6 / 26.8 / 47.8 / 88.2,
  ESS 0.213 / 0.233 / 0.092 / 0.134.
- `sc_g.py 50000 5 2` gives +4.26 (always), −1.70 (never) and +4.26 (difference).
- `sb_key.py` patches `classify_key` and runs an S-b fit (n = 2,000, `n_folds=5`, one-step, two
  causes, T = 4). It lands on **`G32.competing`**. The key's treatment axis is
  `('held','2','2','2','2')`, its splitting is `cross_fitted`, and it is iid with no qualifiers.
- `sc_o.py` runs the S-c O arm at T = 5 with `n_folds=5`. Declared
  `treatment_probabilities={A_t: {0: col, 1: col}}` and `censoring_probabilities={C_t: col}`
  are accepted, and the fit runs. Its key carries `known_treatment@t` and `known_censoring@t`
  and matches no row, which is harmless for an oracle arm.

Line references verified at the base commit:

| reference | content |
| --- | --- |
| `hazard.py:1425-1428` | the no-event rule |
| `_support.py:837` | `_adaptive_qualifiers` |
| `_support.py:1717-1734` | `SupportRow.matches` |
| `library.py:112-128` | `_validate_learner` |
| `sequential.py:5958-5962` | `_targeted_step` reads `regression_target` and `constant_folds` |
| `sequential.py:4560-4600` | `constant_nodes` and `boundary_cells` |
| `sequential.py:4962-4967` | the per-horizon seed |
| `estimator.py:12188-12210` | the hazard replay from `draw.initial_hazards` |
| `test_planned_fits_refit.py:59-77` | `_final_estimators` |

## Review 1 findings

| finding | status | note |
| --- | --- | --- |
| B1 | resolved | Every gated G target is at least 2.5 SD at n = 2,000, and four of these numbers were re-run here (above). At 2.5 SD the expected coverage is about 0.30. Targets under 2.5 SD are reported, not gated |
| B2 | resolved | Treatment is persistent, and the budget was reproduced exactly. The O arm is feasible with the package API (`sc_o.py`) |
| M1 | resolved | The regimen pass sets `A_s = d_s` and `C_s = 1`, and each horizon has its own seed. The plan adds the witness and the mutation controls. See M-a for the stitched `initial` field, which the fix does not reach |
| M2 | resolved | Every listed composition is now refused or supported. See m-c on `mechanism_law="sample"` |
| M3 | partly | S-b now lands on `G32.competing` (verified). The `in_sample_network` hook as specified cannot fire on an iid fit (M-b) |
| M4 | resolved | |
| M5 | resolved | |
| M6 | resolved | The `regression_target` and `constant_folds` definitions match `StitchedInitial` (`sequential.py:5175-5212`, `:5655-5697`). See N-c |
| m1 | resolved | See N-a on the stated `Y` range |
| m2 | resolved | |
| m3 | resolved | The iterated-mean replay refits today (`estimator.py:12210ff` needs `outcome_learner`). So the draw must gain a retained `StitchedInitial` field, and 3.5 should name it. No new finding |
| m4 | resolved | |
| m5 | partly | `("nodes", T)` is dropped, and the joint learner is reported in the nuisance list. "Built sorted" is unsafe (m-a) |
| m6 | resolved | |
| m7 | resolved | |
| m8 | resolved | The field is specified. Its type and scope need a correction (m-b) |
| N1 | resolved | lines verified |
| N2 | resolved | |
| N3 | resolved | |
| Q1-Q4 | adopted | |

## New findings

### M-a (major). The stitched `initial` at node t must be the regimen-pass `Q̂_t` on every at-risk row, not only on the followers through t

The shipped recursion fits node t on the followers through t. It predicts for the units that
followed through t − 1 (`sequential.py:15-18`). `NodeInputs.at_risk` holds the
"regimen-consistent" rows through t − 1, and `trained_on` holds the followers through t
(`sequential.py:644-650`). The fluctuation at t updates the at-risk rows, and their targeted
value becomes `Z_{t−1}`.

An at-risk row with `A_t ≠ d_t`, or one censored at t, therefore needs `Q̂_t(H_t, d_t, C_t = 1)`.
The 2.3 field table says only "the fold network's `Q̂^{r,k}_t` on its held-out rows". It names
the regimen pass for `regression_target` but not for `initial`. If those rows take the
observed-pass head, the result is a different estimand. The difference vanishes when everyone
follows and nobody is censored, which is the blind case CLAUDE.md warns about. The M1 witness checks
the learner's `V̂`, not the stitched field. The stub seam test cannot catch it, because the stub
returns shipped values.

Remediation:

- In the 2.3 table, define `initial[t]` as `V̂^{r,k}_t` from the regimen pass on every at-risk
  row. It equals the observed pass on the followers through t.
- Add a witness: on a panel where some at-risk rows at t have `A_t ≠ d_t` or `C_t = 0`, the
  stitched `initial[t]` on those rows equals the regimen-pass value.
- Add a mutation control: stitching the observed-pass head moves the estimate.

### M-b (major). `in_sample_network` cannot live in `_adaptive_qualifiers`: that function returns empty for every non-`t` fit

`_adaptive_qualifiers` begins with `if key.dependence != "t" or not adaptive_nuisance(learners):
return frozenset()` (`_support.py:844-845`). An iid in-sample MLP or `HazardNetwork` fit would
therefore never carry the qualifier. It would keep `T01.continuous`, `G30.*`, `G31.*` or
`G63.held.in_sample`, and the section 0 and 3.6 claim would be false. The pinned test would fail,
but the plan names the wrong mechanism.

Remediation:

- Add the qualifier in a separate helper called beside `_adaptive_qualifiers` at both call
  sites (`_support.py:1340` point and `:1553` longitudinal), independent of dependence.
- Key the qualifier on `key.splitting[0] == "in_sample"` rather than on `n_folds=1`.
- Read the candidates of a `SuperLearner`.
- State that the qualifier is not in `SOFT_QUALIFIERS`, so no row that lacks it covers the fit.
  That is the intent, and it is consistent with `differing_axes` (`:463-467`).

### m-a (minor). "Options built sorted" would unmatch every longitudinal row

`longitudinal_key` builds `options` in a fixed, unsorted order (`_support.py:1521-1539`).
`long_row` builds the rows' keys in the same order (`_support_rows.py:4480-4496`), and `differing_axes`
compares tuples by equality. Sorting in one place breaks every match. It also contradicts "every
other fit's key is unchanged". Remediation: append `("joint_learner", "td_transformer")` at the end
of a joint key only, leave the order alone, and fix the docstring rather than the code.

### m-b (minor). `excluded_learners` type and scope

- 3.6 types the field `tuple[type, ...]` but says it matches "by qualified class name, so no
  torch import". Pick one: `tuple[str, ...]` of qualified names fits the stated reason.
- `matches` sees only the role-to-class mapping: `outcome`, `pseudo`, `treatment`, `censoring`
  and `competing`, or `outcome`, `treatment` and `missingness` on a point fit. An MLP inside a
  `SuperLearner`, or in a density or ratio classifier slot, is not "in any nuisance slot" there.
  Say "in any role of the fit's learner mapping".
- State the reading for a fit that uses an excluded class in one role only. It drops off the
  generic row, fails the learner-named row, and reads experimental. That is defensible, but it
  should be stated.

### m-c (minor). `mechanism_law="sample"` is listed as supported with "declared factor kept bitwise"

Under `"sample"`, the shipped path estimates the tilted probability at each declared node with
the node's learner (`data.py:631-640`), so the factor is not the declaration. Remediation: specify
which learner fits the tilt on a joint fit (the shipped `fit_mechanism` with `treatment_learner`,
or its default), restrict the bitwise test to `"target"`, or refuse `"sample"`.

### m-d (minor). The frozen-node mask must leave the censoring node's L and A tokens visible

2.3 says "nodes frozen after an event or censoring" are masked. A follower censored at t+1 has
observed `L_{t+1}` and `A_{t+1}`, and the regimen pass reads `Q̂_{t+1}` at its `C_{t+1}` token. Say
that freezing starts at the node after censoring, so that this read is not made at a masked token.

### m-e (minor). S-a's G-miss arm

5.1 says the design test computes G-miss's bias, but it does not say whether G-miss is gated.
Apply the common control rule to it: gated only if it reaches 2.5 SD.

### N-a (nit). S-a `Y` range

The support of `Y` is [−4.67, 6.33]. In 200,000 draws `Y` spans [−3.7, 4.75]. "About
[−4.3, 6.4]" is neither. `q_bounds = (−5, 6.5)` contains the support. The check ran with
`q_bounds = (−5, 6)`, which changes no quoted number.

### N-b (nit). S-b's O arm

O's sequential logistic pseudo-hazards are misspecified for a softmax law. O is still
calibrated, because `g` and the censoring law are main-terms logistic, so O is correctly specified
through the mechanism and double robustness applies. Say that is why O is a valid oracle.

### N-c (nit). `constant_folds` arises only at classification nodes

The shipped recursion records constant folds only for a 0/1 target (`sequential.py:3662`). On
the joint path that is the horizon node, where `Z = Y_k`. "As the shipped recursion computes
them" covers this, but say so.

## Open questions

- **Q1.** At T = 10 the never-treat ESS is about 270 of 2,000, and the always-treat ESS about
  185. Should the declaration smoke check O's SE ratio at T = 10 before sizing J? Recommend yes:
  O gates every J reading, and its calibration at these ESS values has not been run.

## Remediation (plan rev 2.1)

| finding | outcome | plan section | note |
| --- | --- | --- | --- |
| M-a | adopted | 2.3 (field table), 4 | stitched `initial[t]` is the regimen-pass `Q̂_t` on every at-risk held-out row; witness and mutation control added |
| M-b | adopted | 3.6 | separate `_network_qualifiers` at both call sites, reading candidates and pipeline steps (already so in the PR A code) |
| m-a | adopted | 3.5 | option appended at the end; docstring corrected instead of sorting |
| m-b | adopted | 3.6 | `tuple[str, ...]`; matches any role of the learner mapping; nested networks stay on the generic row |
| m-c | adopted | 1, 4 | `mechanism_law="sample"` refused with the joint learner; bitwise test under `"target"` |
| m-d | adopted | 2.3 | freezing starts after the censoring node's `C_t` token |
| m-e | adopted | 5.1 | G-miss under the common control rule |
| N-a, N-b, N-c | adopted | 5.1, 5.2, 2.3 | |
| Q1 | adopted | 5.3 | the smoke reads O's SE ratio at T = 10 before R is fixed |
