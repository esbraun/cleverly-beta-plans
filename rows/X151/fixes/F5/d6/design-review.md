# X151-F5 D6 design review (Opus, independent)

Reviewed at plans `6f4ea0c0a` and cleverly-tmle `606979f13b`. I read all of `d6/`, D5's
`result/result.md` and `declaration.md`, plan §6b and §7, and the tmle diff `7850bdf692..606979f13b`.
I ran `pytest test_d6_select.py` (12 passed) and `tests/unit/test_arm_leverage.py` (46 passed). The
only D5 numbers used below are those the declaration discloses: 0.906, 0.913 with df at c_fac, and
0.943 at b = 4.

**Verdict: not ready to launch. Amend first (A to D below), re-run the OC, then pin.** `RUN` stays
unset.

The run is cheap, and the plumbing is sound. But rule 6' says "D6 is not rerun with other
constants", so this is the only attempt. Two design faults would make it fail even if a correct
clustered fix exists:

- the gates re-test D5's accepted, unchanged residual at much higher power;
- only one candidate arm is live, and its size is not derived.

## What is sound

- **Law.** D3's mix law has no cluster effect (`d3laws.py`: "no cluster effect", ICC = 0). Clusters
  enter only through the propensity, so the true variance is the same for `_id` and `_noid`. The
  twin comparison isolates the estimator, which is the right design.
- **Shipped code reproduces the arms.** `d6.py` records the library's own `with_arm_leverage` call
  and forms each arm by calling it again with the module constants patched.
  - `cluster_arm_allowance` and the `CLUSTER_ARM_LABEL` branch read module globals at call time,
    so the patch takes effect. Nothing else in `src/` reads the constants.
  - The parity check against `apply_leverage` at the independently computed term (1e-12) and the
    check "shipped interval = A0" close the loop. `_defaults_check` guards the defaults. This is
    not an emulation.
- **Seeds.** The seed streams `x151-f5-d6` (run), `-oc`, `-smoke`, `-select` and `x151-f5-d5`
  have distinct crc32 values. Spawn keys are crc32 of the cell name, so `_id` and `_noid` draw
  independently.
- **Defect exits.** The selection stops on missing, duplicate or mis-provenanced units, on any
  difference from A0 on unclustered cells or ct, and on any mismatch between T and the twin label.
- **Q4: ungated twins.** Correct. The twins feed rule 3 only, and their own near-floor coverage was
  gated in D5.
- **Q5: incremental control share.** Correct. D6 asks about the arm's increment over the shipped
  rule. T's outcome-blind cost (8 of 298 iid_equal100 ATT fits newly labelled, kept share 0.973)
  fails the bar for a real reason: it labels control fits that are not short.
- **Q6: `inference.md`.** Waiting for the selection is fine. The code TODOs cite D6.
- **Brief.** The brief is complete: pin, guards, checkpoints, keepalive, no reading of units, and
  the report path.

## Findings

### A (major). Rules 1-2 gate fits that no arm changes, at 2.5-5 times D5's power

The pooled 0.95 test (rule 2) and the per-cell bands (rule 1) run over all supported fits of the 14
clustered cells. Two things have changed since D5:

- the pool is now only the hardest cells;
- R is 10,000 on the near laws, against D5's 2,000. A merged band of about 30,000 fits rejects a
  true pooled coverage of 0.946 about half the time.

D5's own near-floor pool was 0.9434, and D5 accepted it. Plan §6b.3 says that the near-floor
shortfall on c_lab is shared by unclustered fits.

The forecast shows the effect directly. **T fails rule 2 in 60 of 60 runs** ('contrast, arm mean'
48, 'arm mean' 12). Its rule 1 also rejects ATT30_0.8 EY1 in 0.30 of runs. T removes every stratum
fit and leaves every other interval at A0. Removing short fits cannot lower a band, so these
failures come from c_fac ≥ F fits that D6 does not touch.

This is the "shortfall at c_fac ≥ F" of Q3. It does not show that a 1/c_fac form is wrong:

- A1 and A2 already act at every c_fac, not only below F;
- the shortfall is the residual of D5's iid rule, re-read at higher power.

A2 passes rule 2 mostly because it also widens those unrelated fits. A stratum fix that leaves
them alone cannot pass.

**Amendment.**

- Gate rules 1-2 on the fits the arms are meant to fix: the per-cell c_fac < F bands, plus one
  pooled c_fac < F band per group under rule 2's tests.
- Add a guard: **no rule 1 or rule 2 rejection outside the stratum that A0 does not also show on
  the same fits.** A1 and A2 only widen, and T only drops fits, so a new rejection can come only
  from T's change of composition.
- Report the full rules 1-2 and file A0's non-stratum rejections under rule 4'. They belong to D5's
  rule, not to the arm.

A0 can still fail. The forecast has it rejected on the L0.02 c_fac < F band in 1.00 of runs.

### B (major). One live candidate, and its size is not derived

**A1 is ruled out by the disclosed evidence.** At (c_fac, r_fac) = (17, 23), A1 widens the
interval by ×1.0165. Moving the df to c_fac − 1, the D5 reading, widens it by ×1.0222. The
first-order κ/ν term understates t² at these ν: t²/z² is 1.170 against 1 + κ/16 = 1.151.

A normal map of the disclosed 0.906 reproduces the disclosed 0.913 at ×1.022 exactly. The same map
puts A1 at 0.911. A1 is weaker than a fix already seen to fall short.

A1's derivation also assumes that the row reference t(r − 1) is the Satterthwaite df. Plan §6b.2
says t(vs − 1) is an allowance. With Bernoulli residuals near 0.5, the row df is several times vs.
So no first-order "transfer" from rows to clusters can be derived.

**A2 is the only live arm, at ×1.062.** The same map puts it at 0.925 for L0.02 EY1, which would
pass rule 1's test but has no margin. The disclosed b = 4 is ×1.100, which the map puts at 0.935,
against the 0.943 observed. κ/c_fac reads the t term twice. It is a bracket, not a derived size.

**What theory supports.** The order 1/c_fac is derived. Both the cluster leverage bias −1/vs_cl
(§6b.3) and the variance noise of the cluster-summed V̂ scale with it. The constant is not derived.
That is exactly §6b.2's position on b: "the order is derived, the size 2 + b is selected", and
D5 took the smallest passing grid point.

**Amendment.** Add **A3: a_cl = 4, no transfer**, ordered after A2. It costs no fits.

- 4 is the top of D5's pre-declared b grid, applied to clustered fits only. Its relevance comes
  from the b = 4 reading that the declaration already discloses. Say that in the declaration.
- Smallest-passing order (A1, A2, A3) bounds over-coverage, as D5's b grid did.
- Keep A1 as the theory arm (it is free), but state that it is expected to fail.

Without a bracket arm, rule 6' forecloses a fix that the disclosed evidence says exists.

### C (moderate). The twin H0 d ≥ 0 is stricter than E4 when the twin covers about 0.945 or more

Holm at 0.01 over 34 pairs gives a first-step z of −3.62. When d = −0.015, which is a stratum at
E4's 0.935 against a twin at 0.95, the rejection probability is:

| stratum fits | rejection probability |
| --- | --- |
| 5400 | 0.56 |
| 2200 | 0.22 |

Rule 1 already gates the stratum absolutely at 0.935.

**Amendment.** Use H0: d ≥ −δ, with δ = 0.95 − 0.935 = 0.015, which is E4's own tolerance.
p = Phi((d + δ) / se). With this margin, A0's disclosed d of −0.029 is still rejected in about 0.36
of runs at 5400 fits, and rule 1 rejects A0 on its own.

### D (moderate). The OC is pessimistic in a known way, and needs a re-run after A to C

A2's twin failures come from L0.03/EY1 (0.55), L0.02/EY0 (0.47) and L0.04/EY1 (0.20). The
declaration notes that the D5 strata behind them held about 86 and about 375 fits. A plug-in that
resamples those strata to D6's R treats their noise as truth.

Re-forecast with the strata shrunk:

- a beta-binomial per (law, estimand), shrunk toward the law family's c_fac-binned coverage;
- or at least excluding pairs below 400 D5 fits from the plug-in truth.

Record P(select) per arm under the amended rules. The figure 0.83 is not a property of the
amended design.

### E (minor). Q1, the interval-shape confound, is small at these truths

EY1 = 0.561 and ATE = 0.145. At p = 0.56 and SE 0.07, the range-logit interval is [0.422, 0.690]
and the identity interval is [0.423, 0.697]. The logit interval is narrower, so shape cannot
explain why the twin covers better. The margin in C absorbs the rest.

### F (nits, not edited)

- The declaration calls A0 "the mutation control". A0 can legitimately pass ("did not replicate"),
  so it is the null arm. The mutation controls are the monkeypatch test (allowance dropped) and the
  parity checks. Reword it.
- Q7: once B is adopted, say explicitly that A1 is the quantile-free version of the viewed df
  reading, and weaker.
- T cannot pass rule 4. Mark it "measured, not expected selectable" so a T outcome is not read as
  a near miss.

## Path to launch

1. Amend `d6_select.py` and the declaration for A (stratum-scoped gates with the no-new-rejection
   guard), B (A3 = 4, no transfer) and C (δ = 0.015). Extend `test_d6_select.py`:
   - a synthetic run where T or A3 fixes the stratum while unchanged c_fac ≥ F fits pool at 0.944
     must pass;
   - an arm that creates a new out-of-stratum rejection must fail.
2. Re-run the OC with shrinkage (D) and record it.
3. Commit, then pin `RUN` in a commit that touches only that line.

The library needs no change: A3 is `CLUSTER_ARM_ALLOWANCE = 4.0` with `CLUSTER_ARM_TRANSFER = False`.
