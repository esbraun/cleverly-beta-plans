# X130 split review 2: rows X131, X132, X133 after the review-1 remediation

2026-11-30. Narrow repeat review of the remediation of `guide/learner-assessment/split-review.md` (review 1), at
plans commit c2e2864a on `claude/project-thread-2q1eja`. It reads review 1 and its remediation table,
the three scopes, the new `progress.md` section, TRACKER rows 112 to 114 and the IDs line, and
`git diff f09c60a2 c2e2864a`. Code is at cleverly-tmle main `69f2ff1e`. Three sources were downloaded
again and re-read first-hand at the changed claims: arXiv 2411.06342v3 sec. 2.2, 2306.10590v4
secs. 3.2, 3.3 and 5 (Thms. 3.1 and 3.2, (3.3) to (3.7), Remark 5.1), and 1811.11347v1 App. B.5.

## Verdict

**Amend.** Every review-1 finding is resolved or resolved in substance, and the changed citations
hold against the sources. One new major: the remediation of M4 swapped in two X133 mutation
controls, and neither is shown to fail on a wrong implementation. One of them is an alternative
estimator that the paper itself names. The minors are wording and carry-over fixes. None of them
changes a row's scope.

Counts: 0 blocking, 1 major, 6 minor, 2 nits.

## Findings

### M1. X133: neither of the two new mutation controls is shown to fail

- **Location.** `rows/X133/scope.md`, "Validation study", bullet 4. Review 1 remediation row M4.
- **Defect.**
  - **`Sigma_hat` from the estimation fold.** This is not clearly a wrong implementation. Liu,
    Mukherjee and Robins, Remark 5.1, point to a "new class of empirical HOIF estimators" (Liu and
    Li 2023) that works "by replacing `Sigma_hat_k` computed from the training sample by that
    computed from the estimation sample". Plugged into (3.5), it changes the bias by an amount that
    no read source bounds from below. So the cell may pass on the mutated code.
  - **The third-order term dropped.** Thm. 3.1(1) gives only an upper bound,
    `|EB_2,k| <~ L_b,k L_p,k ||Sigma_hat - Sigma||`. At the boundary law that bound is at most about
    `delta * sqrt(log k)` SEs, and it shrinks as the training fold grows. Sec. 5 (the Table 2
    discussion) reports that the authors "did not see much improvement of using `IF22->33`
    instead of `IF22(Sigma_hat)`" in either simulation setup. Review 1 said to keep this drop only as
    a descriptive cell. The remediation table instead lists it as a mutation that "bites", and it
    gives no argument.
  - **Why it matters.** CLAUDE.md asks for "a deliberate-mutation control that fails when that
    component is wrong". After the remediation, the study still has no control that is known to
    fail.
- **Fix.**
  - Add a mutation that fails by construction at the boundary law: drop the
    `z * se_hat[IF22->33,k] / se_hat[psi_1]` term of (3.7). Where `|Bias_k| = delta * SE`, the
    mutated test rejects about half the time, against `alpha` for the correct test.
  - Keep the `Sigma_hat` swap and the third-order drop as descriptive cells at the boundary law.
    Cite Remark 5.1 for the first.
  - Fix the remediation table's M4 line to match.

### m1. X133: the boundary law sits at the test's own boundary only under Cauchy-Schwarz equality

- **Location.** `rows/X133/scope.md`, "Validation study", bullet 1.
- **Defect.** The test reads `Bias_k`, and eq. (1.5) gives `|Bias_k| <= CSBias_k <= CSBias`. A law
  with `CSBias = delta * SE` whose nuisance errors are not in the span of `z_k`, or are not
  collinear, has `|Bias_k|` well below `delta * SE`. It then sits inside the region where the test
  does not reject, and the level cell again reads near 0. That is the problem that M4 of review 1
  was raised to fix. The M1 mutation above also needs `|Bias_k|` at the threshold.
- **Fix.** Build the perturbations so that `lambda^{1/2}(b_hat - b)` and `lambda^{1/2}(p_hat - p)` lie
  in the span of `lambda^{1/2} z_k` and are proportional. Then `Bias_k = CSBias = delta * SE`.
  Note that the perturbations depend on the basis.

### m2. X131 Part A: Breslow step curves meet Thm. B.2 only approximately

- **Location.** `rows/X131/scope.md`, Part A, first paragraph ("that is this family's setting and
  no other's").
- **Defect.** Thm. B.2 needs a strictly decreasing `S`. `continuous_survival` fits Cox models and
  refits them with the Breslow baseline (`continuous-time-survival.md:39-40`), so the out-of-fold
  curve is a product-limit step function:
  - its atoms sit at the training-fold event times;
  - it is flat past the last of them.

  Review 1 said this family is covered "approximately". The scope drops that word.
- **Fix.**
  - Say "approximately".
  - Have Part A's plan either bound the effect of the atoms (each is `O_p(1/n)`, as the page's
    line 105 states) and of the flat tail, or apply the randomized PIT within jumps, which Part C
    plans anyway.

### m3. X131 Part A: review 1's tie convention under the role swap is not carried

- **Location.** `rows/X131/scope.md`, Part A, bullet 1. Review 1 M2 fix, last sentence.
- **Defect.** Haider et al.'s `N_k` counts a row as an event when `S_d >= S_c` (proof of Thm. B.2).
  With the roles swapped for the censoring curve, a tie goes the other way unless the plan says
  otherwise. Ties occur on the library's data: the page names tied events "as in a bootstrap
  resample" (`continuous-time-survival.md:97`).
- **Fix.** Add one clause: the swap's tie convention is stated in Part A's plan, together with the
  event-before-censoring rule that the fit itself uses.

### m4. The survey still states four claims that the remediation withdrew

- **Location.** `guide/learner-assessment/survey.md`:
  - sec. 2, T3 (competing risks: "refuse");
  - T4 ("L7 eq. (2) and the following remark show" that the slope is insensitive);
  - sec. 4.1, amendment (b) (SNMM rows "for any learner");
  - Row 3 ("the case L7 names");
  - Row 4 (test (3.2), and an IF33 drop that "must inflate the level").
- **Defect.** `progress.md` sends X130's later revisions to "`survey.md` sec. 3 and 4.1", and each
  scope cites the survey as its origin. A reader who opens the survey meets the text that review 1
  overturned.
- **Fix.** Add one line under the survey's title: where they differ, the scopes and `progress.md`
  supersede secs. 2 to 4. Or correct those five cells.

### m5. X132: the slope-near-1 law has a comparison cell but no pilot gate

- **Location.** `rows/X132/scope.md` (closed row; at plans ae1962b0f5), "Validation study". Review 1 M3 fix, last bullet.
- **Defect.** The law is the row's own construction. Nothing yet shows that an omitted interaction
  with weak overlap keeps the logistic recalibration slope near 1. The scope reads the slope only as
  a comparison cell, inside the main study. If the slope departs from 1 there, the study's
  motivating cell is lost after the compute has been spent.
- **Fix.** Make the slope reading on that law a pilot step before the study. Rebuild the law if the
  slope's interval excludes 1.

### m6. The question for Eric that the scopes rely on is not on the TRACKER rows

- **Location.** TRACKER rows 112 and 113, "next step".
- **Defect.** The scopes and `progress.md` say Eric "is asked to confirm" whether the 2026-11-14
  decision covers validation tools that read a shipped non-TMLE fit. The X130 Part D SNMM item
  waits on the same answer. The TRACKER next steps say only "Eric looks at the proposed split". The
  coordinator relays from TRACKER, so the question can be lost.
- **Fix.** Append to the next step of rows 112 and 113: "and answers whether the 2026-11-14
  decision covers validation tools that read a non-TMLE fit (X132 `structural`, X130 Part D)".

### N1. X131: conditional independence is the row's own small extension of Thm. B.2

`rows/X131/scope.md`, Part A. Haider et al. assume `c ⊥ d` unconditionally (App. B.5, before
Lemma 1). The scope writes "`C` independent of `T` given `x`". That version follows by conditioning
the proof's two factorizations on `x`, since `S(d | x) ~ U(0, 1)` given each `x`. The extension is
right. Say that it is the row's one-line extension.

### N2. X131 Part C: time rescaling is natively a multi-event result

The time-rescaling theorem is stated for a point process with a conditional intensity, so a
recurrent visit process is its home case rather than an exception. I did not read the source
first-hand. Part C's refusal ("unless the same source covers it") is conditional, so the
expectation that the source covers the visit intensity should be checked when it is read.

## Status of review 1's findings

| finding | status | evidence |
| --- | --- | --- |
| M1 | resolved (wording in m2) | Part A is `continuous_survival` only. Part C plans a randomized PIT and time rescaling, gated on sources, or refuses |
| M2 | resolved (tie convention in m3) | All-cause and censoring curves kept under competing risks; per-cause check refused |
| M3 | resolved | "Why" is the row's own argument. Checked first-hand: sec. 2.2 says calibration for balance holds iff `pi_n = gamma_0(W, pi_n)`, which is ordinary propensity calibration; the remark after (2) concerns the `l2` error. Pilot in m5 |
| M4 | partly resolved: M1, m1 | Boundary law added. Mutations replaced, but neither is shown to fail |
| M5 | resolved | X132 Part C has `continuous_longitudinal` with the refusal-table storage note. `progress.md` carries the local density check to Parts C and D |
| M6 | resolved (relay in m6) | TMLE only in X131 and X132; `parametric_gformula` excluded; SNMM pending Eric |
| M7 | resolved | X131 Parts A to C; X132 Parts A to C; X133 exits after the pilot and after the derivation |
| m1 | resolved | Baselines and Riesz loss not carried, with reasons |
| m2 | resolved | X132 parts; the cumulative identity is a Part B derivation |
| m3 | resolved | Readings go to `nuisance_models()` first, to `learners()` in the matching X130 part |
| m4 | resolved | X131 Part B is gated on a derived null, or refused |
| m5 | resolved | Checked first-hand: (3.7) with Thm. 3.2 (3.8); (3.2) is Prop. 3.1's generic form; single split; two-arm and per-fold combination in gate 2 |
| m6 | resolved | Pilot first, with a stated exit |
| m7 | resolved | Storage check per part; rules for repeats and declared probabilities |
| m8 | resolved | `progress.md`, "For the Part B, C and D plan revisions" |
| m9 | resolved | Thm. 1 reworded |
| m10 | resolved | IDs line at X134 and row order 115; roadmap section in each "Next step"; grid rows in each study section |
| N1 | resolved | "rejected (detected with this basis)" |
| N2 | resolved | IPCW caveat in X131 Part A |
| N3 | resolved | Docs sentence in `progress.md` |
| N4 | no action | - |

## Commands run

```text
git -C /home/user/cleverly-beta-plans log --oneline -3; git diff f09c60a2 c2e2864a --stat
git diff f09c60a2 c2e2864a -- TRACKER.md
cat guide/process.md (secs. "A row's path" to "Working in this repo"); grep guide/decisions.md 2026-11-30, 2026-11-14
cat guide/learner-assessment/split-review.md rows/X130/progress.md rows/X131/scope.md rows/X132/scope.md rows/X133/scope.md
sed -n 60,175p guide/learner-assessment/survey.md; sed -n 105,140p TRACKER.md
python tools/plans_check.py            # 0 errors, 15 warnings (shallow-clone archive commits)
git -C /home/user/cleverly-tmle rev-parse --short HEAD   # 69f2ff1e
grep -n breslow/tie/grid docs/technical-reference/continuous-time-survival.md (lines 39-40, 93-106)
curl -sSL https://arxiv.org/pdf/{2411.06342v3,2306.10590v4,1811.11347v1}
  -> /tmp/claude-0/x130-split-review2/dl/; pdftotext -layout -> /tmp/claude-0/x130-split-review2/txt/
sed -n 196,254p 2411.06342v3.txt       # sec. 2.2, definition, iff, (1), (2), remark
sed -n 975,1290p 2306.10590v4.txt      # (3.3)-(3.7), Thm. 3.1, Thm. 3.2 (3.8)
sed -n 836,872p, 1738,1905p 2306.10590v4.txt   # Sigma_hat from training sample; sec. 5; Remark 5.1
sed -n 1955,1962p, 2075,2150p 1811.11347v1.txt # c ⊥ d assumption; Thm. B.2 and proof
```

## Remediation (2026-11-30)

| finding | outcome |
| --- | --- |
| M1 | X133: mutation dropping the `z * se_hat` term of (3.7); the other two are descriptive cells; review 1's M4 row corrected |
| m1 | X133: boundary law built with errors in the span of `z_k` and proportional, shown in the plan |
| m2 | X131 Part A: step curves meet Thm. B.2 approximately; ties and steps handled in the plan; false-alarm cell reads it |
| m3 | X131 Part A: Haider's tie convention under the role swap stated |
| m4 | survey header: scopes and `progress.md` supersede secs. 2 to 4 |
| m5 | X132: pilot of the slope-near-1 law before declaration |
| m6 | TRACKER rows 112 and 113 name the question to Eric |
| N1 | X131: independence given `x` stated as the row's own extension |
| N2 | X131 Part C: visit intensity left to the plan once the time-rescaling source is read |
