# RM41 plan review (rev 1)

Reviewer: subagent, 2026-10-14. Plan read: `RM41-plan.md` (rev 1). Code and probe read at
`claude/rm41-drtmle-boosted-g-zu34px` = `b70e9e05` (probe sha256 `b2906fba…`, matches the log).
Run CSVs read from `reviews/rm41/_probe/n*.csv` (not modified).

I ran two small checks. Both scripts live in the session scratchpad and wrote only there.

| check | what it does | cost |
| --- | --- | --- |
| C1 `rm41_check.py` | `cleverly.DRTMLE(cross_fit=False)`, both update orders, with a prefit-mechanism wrapper that returns the probe's independent-draw HGB (`own_ext`'s `g_n`). Then `own_drtmle` at cleverly's initial nuisances from that fit. 30 reps at n = 4,000 and 12 at n = 16,000, the probe's seeds | 43 s, 2 procs |
| C2 `rm41_pop.py` | the population limit of `own_drtmle` at a fixed external `g_n` and fixed GLM `Q̄_n`: `Y → Q̄_0(a, W)` and `1{A=a} → g_0(a|W)` in every score and reduced regression, over 60,000 evaluation `W`. Cells: shipped index `g_n`, index `g_0`, no correction. 20 reps at n = 1,000 and 4,000, 12 at 16,000 | 4.5 min, 2 procs |

C1's `own_drtmle` reproduces the CSV `own_ext` ATE to 4e-16, so cleverly's initial `Q̄_n` equals the
independent GLM and the wrapper hands cleverly exactly `own_ext`'s mechanism.

## Findings

### 1. [major] Section 2.1 reaches the right conclusion, but the committed evidence does not carry it

The conclusion "not a code defect" is correct; C1 confirms it. The probe as committed does not
show it, for three reasons.

- **`own_drtmle` is not a transcription of the published recursion.** The published six-step
  order (cleverly's `"benkeser"` branch, `targeting.py` steps 2–6) is: eq. (8), refit
  `g_{r,1}, g_{r,2}`, eq. (10), refit `Q_r`, eq. (9). `own_drtmle` (`probe.py:119-168`) runs
  prime eq. (8); then `Q_r`, eq. (9), `g_r`, and one joint two-column tilt for eqs. (8) and (10).
  It also tilts each arm's mechanism separately, where cleverly's two-arm route tilts one margin
  (`targeting.py`, `complement_form`). It has no closing pass, and it clips `g_{r,1}` to `[0.01, 1]`
  where cleverly bounds both sides. That is a legitimate *independent solver of the same three
  equations*. The covariates `1/g`, `g_{r,2}/g_{r,1}` and `Q_r/g`, the reduced targets, the
  `A = a` subsetting for `Q_r`, and the arm-0 recoding (`ind = 1 − A`, `g → 1 − g`, `Q̄(0, W)`)
  are all correct. Covariate signs cannot move `psi`, because a tilt solves its score whatever the
  sign. They matter only for the variance, which the probe does not compare.
- **The in-sample paired difference is systematic and grows with n.** `probe.log`: mean −0.050,
  −0.133 and −0.316 SD with spread 0.58, 0.34 and 0.17. At n = 16,000 that is about 27 MC SEs from
  zero. The cited 45% (`targeting.md:109-113`) is a different statistic, a share of an SD on the
  paper law with cross-fitted GLMs. A route difference that grows in SD units cannot by itself
  separate route non-uniqueness from a small defect. Note that cleverly's own two orders differ
  more (`dr_in_bk − dr_in` = −0.48 SD, spread 0.14, at 16,000), and `own_in` sits between them.
- **The cross-fitting row is unpaired.** `dr_cf` (+2.01) and `own_ext` (+1.66) use different
  mechanisms: 10 fold-specific HGBs against one HGB from an independent draw.

C1 closes the gap. At one fixed external mechanism:

| n | cleverly `"drtmle"` − own | cleverly `"benkeser"` − own | `"drtmle"` − `"benkeser"` | bias/SD own; cleverly |
| --- | --- | --- | --- | --- |
| 4,000 (30 reps) | −0.116 (spread 0.29) | −0.122 (0.28) | +0.006 (0.10) | +1.64; +1.52 |
| 16,000 (12 reps) | −0.093 (0.20) | −0.079 (0.15) | −0.014 (0.15) | +1.19; +1.09 |

Units are the `own_ext` MC SD. With the row dependence removed, cleverly's two orders agree to about
0.01 SD. cleverly and own agree to about 0.1 SD and do not drift apart with n. cleverly reproduces
the positive bias. So the in-sample route spread is a symptom of the in-sample term, not of the
code.

**Remediation.** Add a `dr_ext` cell (and `dr_ext_bk`) to `probe.py`. Each is `DRTMLE(cross_fit=False)`
with a learner wrapper whose `fit` is a no-op and whose `predict_proba` returns the independent-draw
HGB. Print the paired `dr_ext − own_ext` line beside the in-sample one, and report mean |d| when you
compare it with the 45% figure. Have `analyze()` print the `tmle_in` against `own_in_tmle` agreement
(max 1.68e-12 over 1,800 estimates, which I reproduced from the CSVs). The plan quotes it, but
`probe.log` does not contain it. Describe `own_drtmle` as "an independent solver of equations
(8)–(10)" and list its route differences. Do not call it a transcription of the Section 3.2
recursion.

### 2. [major] Section 2.2: the remainder formula is not the right identity, and the split should use the page's `R_3`/`R_4`

The plan writes the leftover as `P_0[(g_0 − g_n)/g_n · {Q̄_0 − Q̄ − E(Q̄_0 − Q̄ | g_n)}]`. `Q_r`
conditions on `A = 1` as well as on `g_n` alone. `theorem.md:465-467` drops `A = 1` only because it
conditions on the *pair* `(g_n, g_0)`. With `F = Q̄_0 − Q̄` and `Q_r° = E[F | A = 1, g_n] =
E[g_0 F | g_n]/E[g_0 | g_n]`, the exact leftover is

```text
P_0[(g_0 − g_n)/g_n · (F − Q_r°)] = −P_0[F − Q_r°] = E[ Cov(g_0, F | g_n) / E(g_0 | g_n) ]
```

It is linear in the spread of `g_0` within the level sets of `g_n`, and it vanishes under H2. The
page already has the language for the split.

| cell | page term | bias/SD at n = 1,000 / 4,000 / 16,000 |
| --- | --- | --- |
| `own_ext_g0` | `R_3` alone: the fitted reduction tends to `Q̄_{0,r}`. This is the case-table row "bias `r_n` along `F/g_0`" | +0.66 / +0.50 / +0.26 |
| `own_ext − own_ext_g0`, paired | `R_4`'s failed premise: `‖Q̄_{0n,r} − Q̄_{n,r}‖` stays of order one (`theorem.md:477-481`) | +0.50 / +0.95 / +0.91 (SD of `dr_in`) |
| `own_ext_or ≈ own_ext` | the *fitted* error of `Q_r` is not the cause | +1.82 against +1.51, and so on |

So "the index is the cause" is right in substance. The page's statement should be "`R_3`, plus a
first-order `R_4` because `Q_r` is fitted on `g_n` and not on `g_0`". The remaining +0.5 SD in the
`g_0`-indexed cell is not a confound. It is `R_3`, the term the case table already names, and it
shrinks with n on this law.

C2 turns the attribution into a prediction. The population limit of the estimator at the fixed
`g_n` (no sampling of `A` or `Y`) matches the observed bias:

| n | population limit, index `g_n` | observed `own_ext`, same reps | population, index `g_0` | population, no correction |
| --- | --- | --- | --- | --- |
| 1,000 | +1.64 (se 0.05; all 20 reps, no filter) | +1.32 (11 kept) | +0.82 | +0.42 |
| 4,000 | +1.50 (0.08) | +1.34 | +0.27 | −0.10 |
| 16,000 | +1.24 (0.15) | +1.19 | +0.56 | +0.28 |

Units are the `own_ext` MC SD. In 12 of 52 C2 reps, at least one arm of the `g_n`-index fit stopped
at the 60-round cap; the worst score was 8.5e-3. The cross-fitted bias is therefore a term of the
estimator's population limit at the fitted mechanism. No sample-splitting variant can remove it,
including `reduced_crossfit="nested"`. That is a stronger reason for "no fix ships" than the plan
gives.

**Remediation.** Replace the formula with the exact identity above, or with the page's `R_3` and
`R_4`. Add a `pop_ext` cell to the probe that runs C2's population fixed point per replicate. Print
its mean beside `own_ext`, `own_ext_g0` and `own_ext_tmle`. This is the "predicted term" that
`LINEAR-REMAINDER-AUDIT.md` §2 asks a detecting cell to carry.

### 3. [major] Section 2.3: parts 1 and 2 are not additive, and in sample the index acts through the own rows

The plan says the index condition fails "both in sample and cross-fitted" and treats the own-row
term as a second, separate part. The paired cells say otherwise (units: SD of `dr_in`, kept fits):

| paired difference | n = 1,000 | 4,000 | 16,000 |
| --- | --- | --- | --- |
| `own_in − own_in_g0` (index effect, in sample) | +0.12 | −1.39 | −2.19 |
| `own_ext − own_ext_g0` (index effect, external `g`) | +0.50 | +0.95 | +0.91 |
| `own_in − own_ext` (own-row term, shipped index) | −2.30 | −3.92 | −4.10 |
| `own_in_g0 − own_ext_g0` (own-row term, index `g_0`) | −1.82 | −1.60 | −0.98 |
| `own_in_tmle − own_ext_tmle` (own-row term, plain TMLE) | −0.24 | −0.01 | +0.34 |

In sample, the index effect has the opposite sign to the external one, and it grows with n. The
in-sample HGB and the external HGB have the same law as random functions, so every population term
(`R_3`, `R_4`) has the same distribution in both cells. `own_in − own_ext` is therefore the
empirical-process (own-row) term, and it is exact by construction: same `(Y, A, W)` and same `Q̄_n`.
That term grows from −2.3 to −4.1 SD. Its `g_0`-indexed part shrinks with the weight-mean gap. So at
n = 16,000 most of the in-sample bias reaches the estimate through `Q_r` fitted on the overfit
in-sample `g_n`, not through equation (10). This also qualifies the sentence "RM40's exact split
located the same term (`Oqfl`)". At n = 16,000 that split gives `Oqfl` −1.21 and `Wrem` −1.33 of the
−2.54 total (`reviews/rm40/hgb_diagnosis.log`, `dr_qwrong 16000 ate`). The `Wrem` part is the index
channel. It also reconciles the roadmap row's "the conditioning-term proxy does not explain the
bias".

**Remediation.** Restate 2.3 around the paired decomposition: in-sample bias = population term
(the `own_ext` cell, about +1 to +1.7 SD) + own-row term (−2.3 to −4.1 SD). Split the own-row term
into its equation-(10) channel and its `Q_r`-on-`g_n` channel with the `g_0`-indexed pair. Print
these paired lines in `analyze()`. Cite both RM40 numbers, `Oqfl` and `Wrem`.

### 4. [minor] Q2: state the empirical-process attribution as measured, and drop "not in a Donsker class in effect"

Donsker is a property of a class, not of one fit, and "in effect" is not checkable. What the probe
does measure is the empirical-process gap for one relevant function, `f_n = (1_a − g_n)/g_n`.
`√n · (train − fresh)` is about −12.6, −8.2 and −5.1 (from `probe.log` weight means), against an
O(1) scale for a fixed `f`. For the claim "`g_{r,2}` is far from zero", use an identity: a least
squares fit with an intercept reproduces the response mean. So `mean(g_{r,2})` on the fitting rows
equals the training weight mean −0.147, −0.062, −0.023, exactly in `own_in_qonly` (no `g` tilt) and
approximately in `own_in`. The fresh-row sign is the opposite (+0.253, +0.067, +0.017), so in sample
equation (10) corrects in the wrong direction. Also name the branch. With `Q̄` wrong the theorem
works in Appendix A (`M_{1,n}`). The `D_Y` term is negligible there only if `g_{2,n,r} → 0` in
`L_2` inside a Donsker class, which is `M̃_{2,n}`'s shape (`theorem.md:416`).

**Remediation.** Write: "the empirical-process terms are not negligible at these n. The measured
gap is …. Theorem 1's Donsker condition is sufficient and is not checked by a fit. The bias is
consistent with its failure." Answer to Q2: "consistent with" is the right strength for the
*causal attribution* to the Donsker condition. The *existence and size* of the own-row term is
measured exactly (finding 3), so state that part plainly.

### 5. [minor] The convergence filter does not drive the conclusions; show that in the log

Unfiltered bias/SD is unstable, because a few unconverged fits inflate the SD (`own_ext` n = 16,000:
+0.35 unfiltered against +1.03 kept). Robust median/IQR readings over all 200 reps agree with the
kept-fit numbers: `own_ext` +1.67, +1.69, +1.06; `own_ext_g0` +0.56, +0.39, +0.35; `own_in` −1.52,
−2.71, −2.65. At n = 1,000 the 102 dropped `own_ext` fits have the same median error as the kept
ones (0.056 against a mean of 0.054). C2's population limit on all 20 reps gives +1.64. The
n = 1,000 subset is therefore not a selected answer.

**Remediation.** Add one robust line per `own_*` cell (median/IQR over all reps) to `analyze()`. Say
in the page that the n = 1,000 external-mechanism reading is confirmed by the population limit.

### 6. [minor] The plain-TMLE comparison needs its scope and its own status

"Plain TMLE … stays within 0.42 SD … with coverage 0.93 to 1.00 in every cell" holds for the ATE
only. The `tmle_in` arm means cover 0.875 (`ey[1]`) and 0.895 (`ey[0]`) at n = 1,000. More
important, plain TMLE's interval is not established in this case either. `theorem.md:518-520` says
its leftover `P_0[(g_0 − g_n)/g_n · E(Q̄_0 − Q̄ | g_0)]` is first order. On law L the two pieces nearly
cancel: the C2 population limit for plain TMLE is −0.10 to +0.42 SD. Without that caveat, the
theorem page would read as a recommendation of plain TMLE.

**Remediation.** Write "for the ATE", and add one sentence: plain TMLE's interval is not established
here either. The measurement concerns law L only.

### 7. [minor] Case table: do not add a row keyed on learner type

The plan adds the row "`Q̄` wrong, `g` a data-adaptive learner (measured: HGB, in sample or
cross-fitted)". The table's rows are conditions. A learner-type row overlaps the existing
"bias `r_n` along `F/g_0`" row, and it merges two different failures. The cross-fitted HGB is that
row plus a first-order `R_4`. The in-sample fit adds a failed empirical-process condition, which no
row names yet. The finding also holds at one aggressive tuning. `g_hgb` is a bare booster (100
iterations, 15 leaves, no early stopping), and `AGENT-BRIEF.md` notes that a bare HGB propensity is
miscalibrated below 10k rows.

**Remediation.** Add the cross-fitted HGB cell as a second evidence item on the existing `r_n` row,
and say that `Q_r` on `g_n` makes `R_4` first order too. Add one row: "`Q̄` wrong, `g` fitted in
sample by a learner whose empirical-process term is not negligible | an own-row term, measured
larger than the conditioning term | not established | the probe". In the subsection, name the
tuning and do not generalise to "boosting".

### 8. [minor] Documentation targets: two reader-facing pages are missing

The grep for `RM41`, `hgb_diagnosis` and `−2.37` over `docs/` and `tests/` finds only
`docs/roadmap.md` (lines 43, 45, 125-157) and
`docs/technical-reference/method-evidence/dr-tmle-one-inconsistent-nuisance.md:221`. The plan covers
both. No test pins the roadmap rows. Two pages a user reads to choose a configuration would still
lack the measured result, and the more important one concerns the default `cross_fit=True`:

| page | why |
| --- | --- |
| `docs/technical-reference/dr-tmle/targeting.md:174` ("Cross-fitting is not in the theorem") | the shipped 10-fold default gave +1.5 to +2.0 SD and coverage 0.63 to 0.81. C2 shows that this bias is in the population limit, so splitting cannot repair it |
| `docs/technical-reference/dr-tmle/index.md:30-33` and `:85` ("you doubt one nuisance") | add the measured clause and the link to the new subsection |

`cv-tmle.md:16` ("flexible learners … cross-fitting can avoid a Donsker restriction") stays correct
because of its "under its remaining conditions". A one-clause link to the new section is optional.
`diagnostics.md:78-79` needs no change.

### 9. [minor] Coverage readings at R = 200

`AGENT-BRIEF.md` (Coverage readings) asks for 3,000 disjoint draws before a coverage shortfall is
narrated. The rule targets near-nominal readings. These are far off: 0.41 has an MC SE of 0.035, and
0.81 has 0.028. Bias/SD is the primary evidence and is unambiguous, with an MC SE of 0.07.

**Remediation.** Lead each table with bias/SD. Print coverage with its MC SE, and label it a probe
reading at R = 200. Do not run a longer study.

### 10. [nit] Wording and probe hygiene

- 2.2 says the bias "does not shrink in SD units". `own_ext` goes +1.51, +1.66, +1.03, and its `R_3`
  part shrinks. Write "stays above 1 SD up to n = 16,000".
- The `probe.py:36-37` usage line says `(16000, 100)`, but the log has R = 200 at n = 16,000.
- The `probe.py:24` header says "transcribes the recursion" (see finding 1).
- `run()` records the wall time per CSV but not the cleverly commit. Add `git rev-parse HEAD` and
  `cleverly.__file__` to the CSV, as RM40's diagnosis log does for its script.

## Item 3 of the brief: acceptance, "no fix ships", and a warning

- **Acceptance.** The plan meets all three acceptance rows once findings 1-3 are folded in. The
  diagnosis names the cause and classifies it. No defect means no fix test. The property goes on
  the theorem page with the numbers.
- **"No fix ships" is consistent with the rules.** A different index or reduction is a new
  estimator. That needs a new proof of the kind `AGENT-BRIEF.md` excludes (data-adaptive
  selection). The RM40 decision keeps `influence_curve`, because no fit can tell its case-table
  row. The linear-remainder rule ("ships only where the term vanishes") is the general rule. The
  recorded RM40 decision is the DR-TMLE exception, and the page's status paragraph
  (`theorem.md:548-550`) states it. C2 strengthens the case: the cross-fitted bias is in the
  population limit, so no splitting or tuning variant of the shipped estimator removes it.
- **Warning or diagnostic: not in RM41.** No fit-checkable condition separates the rows. A
  learner-type warning would be a heuristic, and roadmap tier d calls a misleading warning a
  defect. One theory-consistent, report-only quantity does exist: the shift `psi_DR − psi_prime`
  in SE units. The prime step is a plain TMLE; `own_in_tmle` equals `tmle_in` to 1.7e-12. In every
  valid row of the case table that shift is `O_P(n^(−1/2))`. Here it is about 2.5 SD. It has no
  calibrated threshold, so it is a new diagnostic with its own contract and evidence ("A new
  capability still needs its own contract and evidence"). At most, open it as a separate low-tier
  roadmap row. Do not add it to this PR.

## Answers to the plan's questions

- **Q1.** As committed, no. The transcription is a different route, and the in-sample paired
  difference grows to −0.32 SD at about 27 MC SEs. The exact TMLE match proves only the outcome
  step. Add the paired fixed-external-mechanism cell (finding 1). With it, yes: cleverly and the
  independent solver agree to about 0.1 SD, and cleverly's two orders agree to 0.01 SD, at a
  mechanism that does not see the rows.
- **Q2.** "Consistent with" is right for the Donsker attribution. The own-row term itself is
  measured exactly by `own_in − own_ext` (−2.3, −3.9, −4.1 SD) and should be stated as measured.
  Drop "not in a Donsker class in effect" (finding 4).
- **Q3.** Leave the notebook. Its table already says "not established", the notebook rules say
  notebooks show working workflows, and a re-execution for one sentence is not warranted. Do update
  `dr-tmle/index.md` and `dr-tmle/targeting.md` (finding 8). They are the decision pages, and the
  cross-fit default is the case users will run.

## Verdict

**Approve with changes. No blocker.** The classification "property of the method, not a code
defect" and "no fix ships" both stand, and the reviewer checks C1 and C2 support them. Before the
theorem-page text is written, fold findings 1-3 into the probe and the plan (the `dr_ext` and
`pop_ext` cells, the `R_3`/`R_4` split, and the paired in-sample decomposition). Then apply the
minor findings.
