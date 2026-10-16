# X43 plan review, rev 2

Reviewer: subagent (Opus), 2026-10-16. I checked the "Rev 2" disposition table and the C1t section
of `X43-plan.md` against the 18 findings of `X43-plan-review.md`. Code is at `cc34e6b7`.

**Verdict: implement.** Rev 2 resolves all 18 findings. It adds two new minor findings, which can
be fixed in the law module and the C1t test during implementation. Counts: blocker 0, major 0,
minor 2.

## The three dispositions checked in depth

| disposition | check | result |
| --- | --- | --- |
| 3: ship all-categorical vector treatments | `_refuse_vector_compositions` returns at `tmle.py:1717-1718` unless the kind is `"vector"`. An all-categorical vector has the kind `"discrete"` with tuple levels (`causal_data.py:293-297`). A longitudinal vector node has the kind `"categorical"` (`longitudinal/data.py:1695-1708`). The tilt over tuples is the categorical tilt under a relabelling. The vector default fit already equals the combined-column fit exactly (`test_point_vector_treatment.py:1035-1042`). C13 extends that test to the tilt. Mixed and dose vectors keep their refusals | correct |
| 5: binary $\delta = f_1/f_0$ | $q(1)=f_1g_1/(f_0g_0+f_1g_1)=(f_1/f_0)g_1/(g_0+(f_1/f_0)g_1)$, which is Kennedy Eq. (1) with $\delta=f_1/f_0$. `(1, d)` gives `d/1 = d` exactly, so it stays bit-identical. `{level0: 0.5}` gives `1/0.5 = 2` exactly. `{level0: 2, level1: 4}` gives `4/2 = 2` exactly. Both meet the 1e-12 targets. M11 fails C5 | correct |
| 2: the complete-case dropout control | X19 ships this design (`longitudinal_incremental_dropout_properties.py:18-19, :182-190`). Under history-dependent dropout, the complete-case fit selects on the history, which also changes the estimated $\pi_t$ among completers. So its limit is in general not $\psi$, and the design test computes the limit exactly. The IC rule (M8) is restated correctly | correct |

The other dispositions match the remediations I proposed: 1 with C1t, 4, 6 to 11, 13 to 18, and 12
apart from its tilt choice.

## Scratch checks

Scripts are in `/tmp/claude-0/x43-review/`. The interpreter is `.venv/bin/python` in the
cleverly-tmle clone.

- `python rev2_check.py`, exit 0, log `rev2_check.log`. The first line is the input to new finding 1.

  ```text
  T_a share 0.056 min_b max_w|coef| 0.0926 psi-psi_nat -0.0223
  T_b share 0.08 min_b max_w|coef| 0.2602 psi-psi_nat -0.0614
  max|ghat-g0| 0.142 max|Qhat-Q0| 0.24
  T_a initial-pair remainder -0.01431
  T_b initial-pair remainder 0.00446
  mu scale 1.0 contrast -0.161 mech share 0.131
  mu scale 2.0 contrast -0.322 mech share 0.289
  mu scale 3.0 contrast -0.483 mech share 0.372
  ```

  - **C1t is feasible.** I used main-terms learners fitted on the exact law: a multinomial
    logistic $\hat g$ in numeric $W$, and a logistic $\hat{\bar Q}$ on $W$ and arm dummies. The
    remainder at the initial pair is 0.014 for T_a and 0.0045 for T_b. Both are above the 1e-3 floor.
  - **The law P share is feasible.** The dropped-term control needs a mechanism share of at least
    0.35. A probe design reaches 0.372 at $\mu$ spread 3: $W$ with 4 values, $g$ in
    $[0.08, 0.7]$ and noise $N(0,1)$.

- `python rev2_cand.py`, exit 0, log `rev2_cand.log`. These are replacement tilts for new finding 1.

  ```text
  {'mid': 2.0, 'low': 0.5} share 0.124
  {'high': 3.0, 'low': 0.5} share 0.089
  {'low': 0.25} share 0.131
  {'mid': 0.25} share 0.143
  {'high': 4.0} share 0.091
  ```

## New findings

### 1. minor: rev 2's tilts on `discrete_law_multi` break the plan's own 4.1 nonzero rule

Evidence. On `discrete_law_multi`, rev 2's `T_a = {"mid": 4.0, "high": 0.25}` gives a mechanism
term share of the EIF variance of 0.056. `T_b = {"low": 3.0}` gives 0.080. Section 4.1 asserts at
least 0.10 in the law module (`rev2_check.log`). So the law module's assertion would fail. Nothing
would pass wrongly. The pair (4.0, 0.25) is needed only for the C6 gap.

Remediation. Keep (4.0, 0.25) for C6 alone. Use `T_a = {"mid": 2.0, "low": 0.5}` (share 0.124)
and `T_b = {"low": 0.25}` (share 0.131) (`rev2_cand.log`).

T_b's single key resolves differently by position: "low" goes to code 0, which is "high". So M10
still fails. T_a's "mid" key also resolves differently by position.

### 2. minor: C1t item 3 is incomplete on the missing-outcome law

Evidence. On `discrete_law_mar_multi` with an estimated $\hat\pi$, the exact remainder has one
more term beyond $E_0[(m^*-m_0)(D^*-D_0)/D^*]$:

$$E_0\sum_a \frac{\delta_a g_{0a}}{D^*}\,\frac{\pi_{0a}-\hat\pi_a}{\hat\pi_a}\,(\bar Q_{0a}-\bar Q^*_a).$$

This is my derivation in review 1, the verified-claims row for 2.1. Item 3 would therefore fail on
the MAR variant unless $\hat\pi$ is the oracle.

Remediation. In the MAR variant of C1t, either pass the oracle $\hat\pi$ or include the term above
in the closed form. Including the term with a misspecified $\hat\pi$ is the stronger witness.
