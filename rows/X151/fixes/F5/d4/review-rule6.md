# X151-F5 d4: rule 6' review (SELECTED: none)

Reviewer: Opus statistical review, declared under rule 6'. Read-only except this file. Inputs:
`declaration.md` (rules, R1–R23, amendments), `plan.md` rev 5.2 §6b, `plan-review-1.md` (design
review of d4), `d4laws.py`, `d4.py`, `d4_select.py`, `result/` (select output), and the library
branch in `cleverly-tmle` (`_arm_leverage._estimand_blocks`, `influence._conditional_effects`,
`_inference_status`).

## Verdict

**Rule 6' stands. D4 selects nothing, and F5 does not ship on D4's data.** The only failing
rule at F = 20 is 3'(a) on the ATT. That failure is real, not a defect in the control. It exposes a
mis-specified ATT label count: the count disagrees with the theory in §6b.2, which the plan itself
relies on. The fix is a theory-derived change to the ATT (and ATC) label count, declared before any
new data is seen and validated on a fresh stream. 0.99, the law set, the Holm thresholds and the
3'(b) limits stay unchanged.

## What D4 showed (from `result/`, confirmatory)

- F = 20: rules 1' and 2' pass at every b ∈ {0,…,4} (Holm rejections 0), and 3'(b) passes at every
  b. 3'(a) fails only on the ATT: the law average is 0.9876 (iid_equal100 0.9760,
  iid_equal100_noid 0.9745, ct_equal100 1.0000). The other estimands pass (ate 0.9964, ey0 0.9981,
  ey1 0.9983). Waiving 3'(a) would have selected b = 0, F = 20. At that point rule 1' has min
  p = 4.84e-04 against a Holm threshold of 1.72e-05.
- F = 25: the ATT is at 0.9740 and the ATE at 0.9900, so 3'(a) fails too.
- F = 15, the plan's expected selection: rule 1' fails at every b, on the SE ratio in the
  near-floor bands of L0.01_noid ey1 and ate (b = 4 still rejects 2), and in places on
  S0.01_4 [2F, 4F). F = 10 fails heavily.
- 3'(b), median / p90 of the width multiplier on iid_equal100_noid: 1.0088 / 1.0280 at b = 0 and
  1.0166 / 1.0526 at b = 4. **Every b passes.** The brief said 3'(b) passes only at b ≤ 3; that is
  a misreading. b = 4 is excluded by rule 6' anyway.

The F = 20 ATT failure was predicted. §6b.5 states that F = 20 and 25 fail 3'(a) on the controls'
ATT share, which D3 put at 0.986 at 20 and 0.974 at 25. They were kept "only as margin for a fresh
draw". D4 drew 0.9876 and 0.9740, matching D3. So the design bet everything on F = 15 passing rule
1', and it did not.

## Q1. Is 3'(a) measuring the right thing for the ATT?

3'(a) measures what it was declared to measure: the share of control-law fits that keep the
`supported` label. **The ATT count it reads is the wrong count.**

- §6b.2 derives vs as the reciprocal of the summed squared leverage of a *one-parameter*
  fluctuation along the clever covariate that the library actually fits.
- The library's ATT fits **one ε on one contrast column** H. In `influence._conditional_effects`,
  the curve is `w*(column*residual + (weight/mass)*(contrast-psi))` from `att_submodel` /
  `_contrast_submodel`. H = 1/p on treated rows and −g/((1−g)p) on control rows.
- The derived ATT count is therefore the vs of the pooled H over *both* blocks:
  `vs_att_pooled = (n_t + S_c)² / (n_t + Q_c)`, where S_c = Σ_c h², Q_c = Σ_c h⁴ and
  h = w·g/(1−g). The 1/p scale cancels.
- `d4laws._h(att=True)` and the library's `_estimand_blocks` instead use the control block alone,
  `S_c²/Q_c`. That ignores the n_t flat-leverage treated rows that share the same ε. The plug-in
  bias relative to the variance is therefore overstated, and the label fires too often. The
  projection term (A/p)(τ − ψ) carries no leverage bias at all, so the true relative bias is
  smaller still.
- In the iid controls, the fits with low ATT counts have kish_att around 410–535 but vs_att of
  12–20: one or two control rows with g near the bound (lbc = 0.025) dominate the control block.
  That is exactly where the control-only count is most misleading, because the treated block is
  large and well behaved.

An earlier design-review line, "the ATT weight g/(1−g) over controls … [is] right", was correct
about the *weight* but did not check *which* rows share the fluctuation parameter. The ATE avoids
the problem because it fits one ε per arm. There the minimum over arms is a conservative stand-in
for the derived `1 + 2(s/vs₁ + (1−s)/vs₀)`, which §6b.7 item 3 records. No such pooled quantity was
defined or stored for the ATT.

**Exploratory evidence (viewed D4 data; diagnostic only, not usable for selection).** ATT coverage
by c_lab bin, over the 34 cross-fitted, non-report-only ATT cells (68,000 fits):

| c_lab bin | n | shipped | b=0 | b=1 | b=2 | b=4 |
|---|---:|---:|---:|---:|---:|---:|
| [0, 5) | 542 | 0.839 | 0.943 | 0.950 | 0.961 | 0.972 |
| [5, 10) | 2718 | 0.848 | 0.936 | 0.948 | 0.953 | 0.964 |
| [10, 15) | 1778 | 0.895 | 0.950 | 0.956 | 0.961 | 0.970 |
| [15, 20) | 690 | 0.939 | 0.968 | 0.972 | 0.974 | 0.984 |
| [20, 27) | 2228 | 0.935 | 0.957 | 0.961 | 0.963 | 0.968 |
| ≥ 27 | 60044 | 0.935–0.949 | 0.950–0.954 | 0.952–0.955 | 0.955–0.956 | 0.958–0.961 |

In the 3'(a) controls, the ATT fits with c_lab < 20 have corrected coverage of 1.000 at b = 0 on
iid_equal100 (n 48; shipped 0.958) and 0.961 on iid_equal100_noid (n 51; shipped 0.843).
ct_equal100 has none.

So the corrected ATT interval is not short where the label fires. The shipped interval is short
(0.84–0.90 below c_lab 15), so the factor and the df cap do real work there. The ATT also
over-covers as b rises (near-floor band 0.957 at b = 0, 0.967 at b = 4). The label withdraws
`supported` from intervals that the correction already repairs. That is a real cost, and it
traces to the count, not to the floor.

**Answer:** the ATT label count is mis-specified relative to the plan's own theory. 3'(a) is the
right control, and it caught that. The floor F = 20 is not wrong for the arm means and the ATE.

## Q2. Were the 0.99 target and its law set defensible? Defect or real cost?

- **Pre-declared and defensible.** 0.99 caps the false-alarm rate of a "not supported" label on
  benign designs at 1%. That is an operating characteristic a user can rely on. The law set
  (iid_equal100 ∪ iid_equal100_noid, and ct_equal100) is the benign reference for an iid-like
  and a clustered study. Amendment 1 (the law average) was argued before launch and simulated. The
  design review also considered dropping the ATT from 3'(a). It rejected that because doing so
  "would drop a declared estimand" (P(rule 6') would have been 0.032 to 0.162). That was the right
  call, and reversing it now, after seeing data, would be exactly the tuning the rules forbid.
- **Not a design defect in the control.** The control did its job: it priced the false-alarm
  cost of the label on benign laws, and the price was too high *for the ATT*. The defect is
  upstream, in the ATT count definition. The design missed it because the count was carried over
  from D3 without re-deriving it against the one-ε submodel.
- **The shortfall is a real cost of the floor *under the current count*.** It is not a real cost
  of flooring a correctly derived ATT count. That distinction is the whole case for option (a)
  over option (b).

## Q3. Recommendation

**Option (a), sharpened: re-derive the ATT/ATC label count from theory, declare it, and validate
it on a fresh stream.**

1. **The change.** For the ATT, set c_lab to `vs_att_pooled` (above) and c_lab on clustered fits
   to its cluster-sum analogue. The ATC is the mirror: the pooled H over the treated block at
   (1−g)/g plus the flat control block. The df cap reads the same c_lab, as now.
2. **Keep the factor on the current control-block count.** Leave c_fac for the ATT on `vs_att`
   (or `vs_cl`). The ATT intervals then stay exactly as validated in D4's rules 1' and 2' (passed
   at every b at F = 20) and stay conservative: the table shows over-coverage, not
   under-coverage. Reading the factor and the label on different counts has precedent in §6b.3
   (factor on vs_cl; label and df on row vs). Moving the factor to the pooled count as well is
   more principled, but it shortens intervals and could re-expose the SATT/steep-tail residual.
   It needs its own validation and is **not** recommended for this round.
3. **No threshold moves.** CONTROL_SHARE 0.99, LAWS_3A, the Holm targets (0.935 / 0.94; 0.95),
   CP99 ≥ 0.92, the 3'(b) limits, the (b, F) grid and the selection order all stay as they are.
   **Why this is not gaming:** the change is to a *count definition*, derived in advance from the
   estimator's own fluctuation submodel (§6b.2), and it applies to the ATT and ATC only. It is
   not fitted to D4's coverage. It is chosen before outcomes are seen on a new seed stream, and
   it is judged by the unchanged rules. The pooled count is also not a free pass. It is ≥ the
   control-block count, but it converges to it when one control row dominates both S_c and Q_c
   relative to n_t. So the label still fires on genuinely degenerate ATT designs, and 3'(a) can
   still fail.
4. **Option (b) is rejected.** F = 20 with a revised 3'(a) (dropping the ATT, lowering 0.99, or
   changing the law set after D4) would be a threshold change made on viewed data. Its only
   justification would be the result it produces.
5. **A fresh run is needed.** Stream `x151-f5-d5` (new seeds, never `x151-f5-d4`):
   - Phase A, full (b, F) grid, C = 1, storing `vs_att_pooled` (and the ATC mirror and the
     cluster analogue) alongside every existing count: **about 6.8 CPU-h**, 120k fits.
   - Phase B, as declared: **about 26.3 CPU-h**.
   - Phase SL: its selection inputs are counts and SL_S0.01_4 is report-only, so D4's SL could
     in principle be reused. **I recommend rerunning it (about 27.2 CPU-h)** so that every input
     to the selection comes from one unseen stream; the saving is not worth a mixed-stream
     argument.
   - **Total about 60 CPU-h** (about 33 if SL is reused, which is defensible but second best).
6. **The outcome-blind design check comes before launch.** Recompute the plan's operating
   characteristic for 3'(a) under the pooled ATT count, using g fits / propensity draws only. No
   outcomes, no coverage. It may be evaluated on D4's g fits to check that the plumbing works,
   with the caveat written down that D4's coverage has been seen. It must not be used to pick F
   or b. Expect F = 20 to become feasible for the ATT. Report P(rule 6') before launch. If
   P(selection at F = 15) stays low (D4's rule 1' failure at 15 is on ey1 and ate, which this
   change does not touch), say so in the declaration rather than hoping.
7. **What changes in the declaration (d5).** Only these:
   - the definition of c_lab and the df cap for the ATT and ATC, citing §6b.2 and the one-ε
     contrast submodel;
   - new stored fields (pooled H count per contrast estimand, row and cluster);
   - a nonzero witness and mutation control: a fixture in which the control block alone gives
     vs < F but the pooled count is ≥ F. One test asserts that the label is withheld, and a
     mutation reverting to the control-block count must fail it. The converse fixture (one
     dominant row, n_t small) must still fire;
   - the seed stream name;
   - a statement that everything else is carried over verbatim from d4.

## Q4. Is shipping F5 now for 0.2.11 (F = 20, b by rule, ATT documented) honest?

**No.**

- The declared procedure returned rule 6'. The declaration says no cell is rerun and no rule is
  reread to change that outcome. Shipping (b = 0, F = 20) is precisely the selection that
  reading 3'(a) away would produce. Documenting the ATT behaviour does not change that: it would
  be an unvalidated threshold choice presented with a validation claim.
- The library branch currently carries provisional constants (ARM_LEVERAGE_ALLOWANCE = 1.0,
  ARM_SUPPORT_FLOOR = 15.0, marked TODO(X151-F5)). F = 15 *failed* rule 1' in D4. So even the
  provisional state cannot be shipped as validated.
- Honest options for 0.2.11: **(i)** leave F5 out and ship it in the next release after d5
  (preferred), or **(ii)** ship the correction as explicitly experimental: no validated-coverage
  claim, no implementation-validation-grid row marked passing, and release notes that state D4
  returned rule 6' and why. Option (ii) is acceptable only if the corrected interval is plainly
  better than the shipped one for users now. The viewed data suggest it is (shipped ATT coverage
  0.84–0.90 at low counts against 0.94 or more corrected), but that is exploratory and must be
  worded as such.

## Action list

1. Record D4 as **SELECTED: none (rule 6')**; do not edit `result/`, seeds or thresholds.
2. Correct the brief's statement on 3'(b): it passes at every b ∈ {0,…,4} at F = 20.
3. Derive and write up `vs_att_pooled` (and the ATC mirror and cluster analogue) as a short
   addendum to plan §6b.2 and §6b.7 item 3, before any new data.
4. Add the pooled count to `d4laws.all_counts` for the d5 copy (the d4 code stays frozen), and to
   the library's `_arm_leverage._estimand_blocks` behind the label only. The factor stays on the
   control-block count.
5. Add the witness and mutation tests in item 7 of Q3.
6. Run the outcome-blind 3'(a) operating-characteristic check under the pooled count, and
   report P(rule 6') and P(F = 15 selected) in the d5 declaration.
7. Write the d5 declaration: carry d4 over verbatim except for item 7 of Q3; new stream
   `x151-f5-d5`.
8. Launch d5: phase A (about 6.8 CPU-h), SL (about 27.2), B (about 26.3), about 60 CPU-h in all.
9. Select by the unchanged rules. Set the library constants only from d5's selection, and remove
   the TODO(X151-F5) markers then.
10. For 0.2.11: leave F5 out (preferred), or ship it as experimental with no validation claim and
    a release note that cites this review.
11. Separately, and later: consider moving the ATT *factor* to the pooled count, as its own
    declared study. It is not part of d5.
