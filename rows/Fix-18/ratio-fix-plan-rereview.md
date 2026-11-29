# Re-review: Fix-18 ratio-fix plan, rev 2

Reviewed: `rows/Fix-18/ratio-fix-plan.md` rev 2 and `ratio-fix-plan-remediation.md` at plans
`main` 8eb84af, with `stage6/so_contrast_check.py`, its log, `perdraw.py` and `perdraw.csv`. Code
and other references are as in the rev 1 review (`/tmp/claude-0/s/ratio-fix-plan-review.md`). I
edited nothing and pushed nothing. My checks ran in about 2 CPU-minutes, with scripts in
`/tmp/claude-0/s/rr/`.

## Verdict: REVISE (narrow)

No blockers remain. B1 to B3 and the eight majors of rev 1 are resolved in substance. The
per-contrast derivation is correct, and both its Monte Carlo check and my rerun pass.

Four new majors remain:

- One is in S1's design: law O as written has an infinite fourth moment.
- Two are in what S2 and S3 decide about the option.
- One is in section 9 question 2, which would let a 50-draw pilot settle a gated decision.

**S1 can proceed once R2-M1 is fixed** (one line in the plan). The other three must be fixed
before S2, before S3, and before Eric answers question 2.

## A correction to my rev 1 review

Rev 1's item 5 and its recommended answer 1 leaned on H1's SE ratio (1.11) and coverage (0.96) on
law H. H1 fits an explicit `SuperLearner`, so the ungrouped logger voided those numbers too. Rev 2
is right to withdraw that evidence and to call the question unmeasured. I withdraw the "about
1.37" figure. The theoretical point stands: with a correct low-dimensional Q, a variance that
tracks var(D0) can over-cover. It is now stated as a possibility, not as a measured fact.

## Status of rev 1 findings

| finding | status | note |
| --- | --- | --- |
| B1 contrast form | **resolved** | Section 3 derives θ̂_jl with one bracket per ratio direction. Checked below. |
| B2 plug-in Q rewards overshoot | **resolved** | The primary reading is S-weighted relative MSE on every law and size. No rule reads Q "above". An r^1.2 control is added. See R2-m2 for a positive control. |
| B3 variance gating reading 3 | **resolved** | S3 claim 1 is on the shipped curve, exactly as in `lawh-study.md`. Claim 2 is on the option's own interval, and over-coverage fails it. |
| M1 claims beyond theory | resolved | The "What it is and is not" list and the docs sentence are correct. |
| M2 member not a sieve in h | resolved | No consistency claim. The replacing arm is withdrawn. There is an out-of-span law (O) and a test witness. See R2-m5 on the witness's cost. |
| M3 lattice doses | resolved in principle | See R2-m3 on the threshold. |
| M4 Ŝ unspecified, S1 blind | resolved | The learner is declared and S1 carries a synthetic heteroscedastic S. |
| M5 S2 power, the `up` bound | resolved | 400 seeds. The 0.93 is confirmed at `plan.md:240` (check 6) and now applies only through that check. See R2-M4 on the determinism control. |
| M6 selection = confirmation | resolved | Disjoint seed blocks; selection chooses only between A1 and A2. |
| M7 regeneration scope | resolved | Option only, and the default question is deferred until the moved studies are listed. |
| M8 medians against 1 | resolved | Read against the oracle arm's median, with the 10th percentile. See R2-m1 on the oracle control's wording. |
| minors 1 to 10, nits | resolved | Exceptions: the npz files stay uncommitted, which is acceptable since the per-draw summaries are committed; and R2-n2 (the S3 disclosure is not yet in `lawh-study.md`). |

I recomputed the section 2 table from `perdraw.csv` and it matches. For example, K stack: relative
MSE 0.247, Q 0.62, one-step Q 0.86 (10th percentile 0.49). J stack plus sieve: 0.103, 0.89, 0.98.
The "4 to 8%" member gain is right (K 0.247 to 0.237, J 0.112 to 0.103).

## The per-contrast one-step derivation, line by line

1. **Target.** With one moving node, the levels' covariance block is θ_jl = E[r_j r_l S_jl], with
   S_jl = E[e_j e_l + carried | A_k, H_k]. Cross terms with the baseline term and between nodes
   vanish by the martingale property, and later cumulative ratios equal r_k. **Correct.**
2. **Estimator.** θ̂_jl = P_n[r̂_j r̂_l T_jl] + {P_n[(r̂_l Ŝ)(A^{dj})] − P_n[r̂_j r̂_l Ŝ]} +
   {P_n[(r̂_j Ŝ)(A^{dl})] − P_n[r̂_j r̂_l Ŝ]}. This is the Gateaux derivative of
   (r_j, r_l) ↦ E[r_j r_l S] in each direction, with the change of measure applied to each.
   **Correct.**
3. **Mean.** E[r̂_j r̂_l S] + E[r_j r̂_l Ŝ] + E[r_l r̂_j Ŝ] − 2E[r̂_j r̂_l Ŝ]. **Correct.**
4. **Remainder.** θ − Eθ̂ = E[(r_j − r̂_j)(r_l − r̂_l)S] + E[r̂_l(r_j − r̂_j)(S − Ŝ)] +
   E[r̂_j(r_l − r̂_l)(S − Ŝ)]. I expanded all three terms. They sum to
   E[r_j r_l S] − E[r̂_j r̂_l S] − E[r_j r̂_l Ŝ] − E[r_l r̂_j Ŝ] + 2E[r̂_j r̂_l Ŝ], which is θ minus
   line 3. **Correct.**
5. **j = l** gives rev 1's single-level form. **Correct.**
6. **`natural`.** With r̂ ≡ 1 and A^{d} = A, the bracket in that direction is
   P_n[r̂_jŜ] − P_n[r̂_jŜ] = 0, exactly. **Correct.**
7. **λᵀΣ̂_osλ for scale minus natural.** The total correction is 2{P_n[φ(A^d)] − P_n[r̂ φ]} with
   φ = r̂_j Ŝ_jj − Ŝ_jn. With a shared last-node residual this is φ = (r̂ − 1)Ŝ, which equals the
   contrast bracket I derived in rev 1. **Correct.** But the sentence "reduces to the single-level
   bracket on r̂_j with T and Ŝ built from the contrast's own residual" is ambiguous (R2-n1).

**Monte Carlo.**

- The committed log (seed 7) shows truth minus one-step against the analytic remainder agreeing to
  within 0.0002 to 0.0010.
- I reran with seed 11 (31 s): gaps of 0.0011, 0.0007, 0.0009 and 0.0015 at Ŝ = S, and 0.0004 to
  0.0016 at Ŝ = 0.5 S. These are as noisy as the committed run.
- Removing the residual noise (plug-in on S rather than e_j e_l) leaves gaps of 0.0004 to 0.0010.
  Those come from the brackets' own Monte Carlo noise.
- A direct check of the change of measure on four seeds gives E[φ(A^d)] − E[rφ(A)] within ±1.2 SE
  of zero (SE 0.0003 at shift 0.4, 0.0015 at 0.8).

So the identity holds. The plan's "within 0.001" is about one Monte Carlo SE, not a tolerance.
Section 5's fast test must use a computed SE (R2-m4).

## Does anything still lean on the void numbers?

No.

- Section 1 uses the remedy-pilot logs only as evidence *of* the defect: zero weight for boosting
  and the forest.
- Everything quantitative about law H comes from the four grouped H2 refits (`stage6/h`, run with
  a logger that kept `groups`) and the oracle arms H3 and H5, which fit no Super Learner.
- Question 2's "b28b848 fixes the matched law at 8,000" is Stage 4 4a, which used no logger.
- Section 3 and question 1 call law H's coverage unmeasured.

## Remaining findings

### Major

**R2-M1. S1 "Laws", law O: an unbounded normal dose under `scale` has an infinite fourth moment.**

- *Issue.* For × 1.25 on a Gaussian dose, E[r^k | h] < ∞ only for k < c²/(c² − 1) = 2.78. That
  makes θ̂ and the plug-in √n-unstable, which section 3 itself states. "Held past 5.5" also does
  nothing for negative doses, which × 1.25 moves further out. O's one-step and plug-in Q would be
  dominated by single draws. The go rules ("≤ 1.10 on every law and size") would then turn on
  noise.
- *Fix.* Truncate O to [0, 6] like K, J and L. Keep the product-interaction mean and the sine
  log-SD, which are what make it out-of-span.

**R2-M2. S2 and S3 declare readings for the option but no decision.**

- *Issue.* Section 8 builds part B into the library (step 5) before S2. Neither S2 nor S3 says
  what a pass or a failure of the one-step readings does: whether the option ships, and under what
  label. S3's claim 2 "gates at the full run's R", but the full run happens only if claim 1's
  pilot does not stop, and section 6 expects claim 1 to fail. In that case claim 2 never gates and
  the option's law H evidence stays at pilot size.
- *Fix.* Declare it:
  - The option ships only if S2's one-step readings 1, 2 and 4 pass on every arm.
  - It is labelled `experimental` on this route unless S3's claim 2 also gates and passes.
  - If S3's full run does not happen, it stays `experimental`, and the docs name S2 as its only
    evidence.
  - A failure in S2 means the option is not shipped in this row.

**R2-M3. Section 9, question 2(a): a pilot cannot answer gated readings, and (a) implicitly waives
reading 3.**

- *Issue.* Under `lawh-study.md`, readings 1 and 5 gate at the full run's sized R. The original
  pilot found that R up to 1,600 might not be enough. A 50-draw pilot can size the full run and can
  stop it; it cannot "answer reading 5". "Then ship b28b848" ships with reading 3, and probably
  reading 4, failing. Doing that waives gated readings, which `lawh-study.md` says return to Eric
  as a failure, not a ship. "It cannot fail in a way not already priced in" assumes the outcome.
- *Fix.* Rewrite (a) as two steps:
  1. Run S3's pilot on the fixed harness (H1 to H5, replicates 50 to 99) to replace the void
     numbers, re-read "sees the defect", and size the full run.
  2. Put an explicit waiver card to Eric: ship b28b848 with reading 3 (and 4) waived, for a stated
     reason, gated on readings 1, 2 and 5 at the sized R; or stop the default change.

  Name the effective-sample-size threshold behind "experimental where ESS is low" (for example the
  one `mtp-density-tails` already uses), or drop the clause.

**R2-M4. S2 "Arms": reproducing the committed 4a to 4c rows to 1e-8 conflicts with floating
library versions.**

- *Issue.* CLAUDE.md lets versions float. `architecture-invariants.md` says committed rows drift
  across platforms in the last bits, and gradient boosting and forest fits move more than that
  across scikit-learn releases. A reproduction failure would then stop or confuse S2 for reasons
  unrelated to the change.
- *Fix.* Use the invariant's A/B replay: run b28b848 and the branch side by side in one
  environment on the same seeds, compare them with `--rtol 0`, and pair S2's readings with that
  base run, not with the committed rows. Report the drift against the committed rows, but do not
  gate on it.

### Minor

1. **R2-m1. S1 "Controls", the oracle arm.**
   - *Issue.* "The oracle arm's one-step Q is within Monte Carlo error of its own mean over draws"
     is true of any quantity.
   - *Fix.* Say "its mean over draws is within Monte Carlo error of 1" (mean-unbiasedness). Keep
     the oracle's median as the reference for the readings.
2. **R2-m2. S1, no positive control.**
   - *Issue.* r^0.8 and r^1.2 show that the readings penalize error. Nothing shows that a truly
     better ratio passes go C at R = 40 or 80.
   - *Fix.* Add r̂ = r̂_A0 + ½(r − r̂_A0). Its relative-MSE ratio to A0 is exactly 0.25 on every
     draw, so it must pass go C. Also give the reason for the 0.75 margin: what gain would matter
     for law H's reading 3, or that it is a screen margin chosen so the effect is unmistakable.
3. **R2-m3. Section 3 scope, the lattice threshold.**
   - *Issue.* "More than 5% of off-atom rows share a dose value" depends on n and on the recording
     precision. A dose recorded to 0.01 on [0, 6] at n = 8,000 is refused, though at that grid a
     × 1.25 move is effectively continuous. The default classifier route on the same data is not
     refused at all, so the option is stricter than the default for the same ill-posedness.
   - *Fix.* Base the rule on the grid spacing relative to the smallest policy move (refuse when the
     modal spacing is at least some fraction of min |d(a) − a| on moved rows), or warn rather than
     refuse. Decide whether the route should warn too.
4. **R2-m4. Section 5, test 2 tolerance.**
   - *Issue.* At 4·10⁶ draws the bracket's Monte Carlo SE is about 0.0003 to 0.0015.
   - *Fix.* Assert |θ − θ̂ − remainder| ≤ 4 × the computed SE, not a fixed 0.001. Check that each
     mutation moves θ̂ by more than 10 SE. Add one `scale` plan, since the study's subject is a
     Jacobian-bearing ratio, even though the identity is generic.
5. **R2-m5. Section 5, test 5 (out-of-span witness).**
   - *Issue.* A Super Learner at n = 32,000, plus the sieve (150 CPU-s or more at 8,000 in the
     probe), will not fit `tests/ci-budget.json`. "Does not fall" is hard to assert.
   - *Fix.* Fit the member alone against an analytic ratio, assert an error floor (error at 32k is
     at least 0.5 × error at 2k), or move the witness into S1, where law O already plays this role.
6. **R2-m6. Section 7, `covariance()` reads Σ̂_os.**
   - *Issue.* θ̂ can make the matrix indefinite.
   - *Fix.* Check positive semidefiniteness. Refuse `covariance()` under the option when it fails,
     with reason text, and record the rate in S2.
7. **R2-m7. S3 "Claim 1 … sizing … exactly as written".**
   - *Issue.* `lawh-study.md` now has two sizing rules: H1's noise (the pilot) and the rev 7 remedy
     pilot's H2/H4 noise.
   - *Fix.* Name the rule S3 uses. Rev 7's remedy-noise rule, which is Eric's choice, seems
     intended.
8. **R2-m8. S1 sizing source.**
   - *Issue.* `perdraw.csv` has 3 to 8 draws per cell, no M, P, B, G or O rows, and only S ≡ 1.
   - *Fix.* Size R from the cost smoke's draws on the synthetic S, or treat 40/80 as a floor.

### Nits

- **R2-n1.** Section 3, "The variance": replace "reduces to the single-level bracket on r̂_j with T
  and Ŝ built from the contrast's own residual" with the explicit form:
  2{P_n[φ(A^d)] − P_n[r̂_j φ]}, φ = r̂_j Ŝ_jj − Ŝ_jn. As worded, it could be implemented as
  φ = r̂_j Ŝ_c, which is wrong.
- **R2-n2.** S3 says `lawh-study.md` "records" that replicates 0 to 3 were read under the grouped
  harness. It does not yet (grep at 8eb84af). Make it a to-do item.
- **R2-n3.** S2's oracle arms 4e, 4g and Stage 1b: say whether they are refitted on the 400 seeds,
  and include them in the 44 CPU-h.

## Section 9

1. **Option, not default:** agree, as written.
2. **If S1 stops part C:** agree with running S3's pilot on the fixed harness first, since valid
   law H numbers are needed for any decision. Disagree with (a) as written (R2-M3). The pilot
   sizes the run and may stop it. Shipping b28b848 with reading 3 failing needs an explicit waiver
   from Eric with its reason, and readings 1, 2 and 5 still gated at the sized R.
3. **Two-claim gating:** agree. Add R2-M2's rule for what claim 2 decides when no full run
   happens.
