# X143 part 5: ruling on C12c's memory-ladder miss

I read these sources and ran nothing:

* `plan-part3.md` section 7, from the plans branch `claude/x143-part5`;
* `external-review/library-audit-2026-12-06/evidence/X143/evidence/part5/README.md` on that branch;
* `rows/X136/scope.md`, `rows/X142/scope.md` and `TRACKER.md` on plans `main` (8c296361).

## Verdict: REVISE

The substance of the proposed ruling holds, but its framing and its owner need changes:

* Judging the analysis by its increment over one refit is right.
* X143 should not fix the fit.
* The proposal presents a new rule, adopted after a miss, as a "reading". It cites the weaker of
  two precedents. It names two possible owners where the scope documents name one.

The four changes below make it an APPROVE.

## 1. Is it a sound reading, or a re-read under a new rule?

It is a new rule. The cell is fixed in section 7: "Memory for every cell: peak above the input
at most 8 designs and 3 GB, and the 30k-100k ladder extrapolated to 1M at most 8 GB." The input
is the pre-call RSS, so the line counts the refit's own working set. The new rule would subtract
one refit's peak. The plan cannot be read that way, and "A miss is fixed in this row" forbids
dropping a miss quietly under a fresh reading.

The new rule is nonetheless the correct measurement of C12's chokepoint, so it can be adopted as
a declared amendment:

* **What C12 targets.** The chokepoint is "policy refuters rebuild a frame per draw", meaning the
  per-draw work around the refit. It is not the cost of a refit.
* **The time line already works this way.** Section 7 judges every C12 cell "by the per-refit
  line (at most 1.3x the fit per refit)". That line measures a refit against a fit. A memory
  line that charges the analysis for the fit's own working set is inconsistent with it.
* **The evidence isolates the fit.** `diag_fitmem.out` shows a plain fit of the same law reaching
  the same 14.2 GB ladder (1406 MB at 100k, 413 MB at 30k). The call adds 46 MB at 100k (3%).
  Its peak stays at about 5.1 designs at both sizes, so refits do not accumulate. With no X143
  code involved, the line still misses.

The amendment must say what it is. It changes the cell's memory rule after C12c missed, because
the cell charged the analysis for the fit. It is not an erratum that restates what the plan
meant.

**C6 is the weaker precedent.** C6 was a disposition made before any run, on a cell that passed
the total-peak lines. Its phrase "a cost of the refit design, not a multiple" was a remark about
1M x 500, not a rule.

**C13 is the strong precedent.** There, a cost the chokepoint exposes but another row owns is
"recorded open under" its owner. X143 "does not close this chokepoint as passing".

The fit's ladder must take the same treatment. X143's C12 cells may pass on the increment, but
X143 does not report the 14.2 GB fit ladder as passing. It records the ladder open under its
owner.

## 2. Should X143 fix the fit's working set itself?

No.

* **The miss is not in X143's code.** A plain fit with no sensitivity or refutation call
  reproduces it.
* **X143's scope does not cover the fit.** That scope is "sensitivity, balance and refutation" (S5
  in TRACKER). The fit's memory belongs to rows that already list it as a chokepoint (section 3).
  A fix in X143 would edit the MTP fit route under another row's ownership and comparison plan.
  It would also leave the same cost in every other MTP caller.
* **C11 points to the ratio route.** On the same law and machine, the binary ATE fit's call peaks
  at 2.59 designs, with its refit, and extrapolates to 7.36 GB. The MTP fit reads 4.94 designs.
  The difference, about 2.3 designs, comes from the continuous-dose classifier ratio route, and
  X142 names that route explicitly.

"A miss is fixed in this row" therefore applies to the increment, which is X143's work. Under the
amended rule the increment has no miss. The fit's ladder is not X143's miss to fix.

## 3. Which row owns the fit's memory

**X142 owns it.** X142's scope (continuous-treatment densities at wide p) lists this route as a
chokepoint: "The classifier density ratio stacks 2 x 0.9n rows per fold (3.3 copies with plain
logistic)". Its candidate fix, "Build the stacked ratio design in one buffer", is the fix for this
ladder. TRACKER already routes the audit's other continuous-dose memory findings to X142 (9v
X179-F4/F7, 9z X158-F9).

X136 (point covariate-matrix copies) owns the generic floor of about 3.1 copies on every point
fit. That floor is also part of the 4.94 designs. X136 has merged A1, A2, B1 and B2a, and B3 is
in progress. File the finding under X142, with a note that X136's point-copy work lowers the
shared floor. Do not split ownership: one fix-table row with X142 as owner.

## The four changes that make it an APPROVE

1. **State the amendment as an amendment**, in `plan-part3.md` section 7 or a part 5 note, dated
   and placed before C12a, C12b and C12d run. Text:

   > The memory line of a refitting C12 cell is judged on the increment: the call's peak above
   > the pre-call RSS, less one refit's peak, measured as a plain fit of the same law above its
   > frame at the same size, in its own process. That increment must stay within 8 designs and
   > 3 GB at R0, and its 30k-100k ladder must stay within 8 GB at 1M.
   >
   > The total peak is still reported and still held to 8 designs and 3 GB at R0. The total
   > ladder is reported and not judged for X143.
   >
   > The amendment was made after C12c's total ladder missed (14.21 GB), because that cell
   > charged the analysis for the fit's own working set (`diag_fitmem.out`).

   This keeps the R0 lines on the total, which C12c passes, and moves only the ladder.

2. **Add a check that refits do not accumulate.** With 8 to 40 refits, an increment measured
   against one refit hides a leak only if each refit's memory is freed. For C12a (40 refits) and
   C12b, record the peak against refit count, or the per-refit VmHWM sequence. Fail if the peak
   grows with the count beyond noise, for example by more than 0.5 design between the first and
   last third of the refits.

3. **Record C12c as measured.** Its total ladder is a miss under the original rule. Its increment
   is 46 MB at 100k, and the increment's ladder must be computed from the 30k diagnostic too.
   Report the increment's ladder figure, not only "46 MB at 100k". Then judge C12c a pass under
   the amended rule.

4. **Route the fit's ladder as an open finding, owner X142** (the C13 treatment).
   * **Fix table:** add a row for the point MTP fit on the classifier ratio route: 4.94 designs
     above the frame at 100k x 100, a 14.2 GB ladder at 1M against the 8 GB line, evidence
     `external-review/library-audit-2026-12-06/evidence/X143/evidence/part5/diag_fitmem.out`.
   * **X143 closing text:** say that C12's cells pass on the increment and that the fit's ladder
     stays open under X142. Do not say that C12 passes the criterion outright.

Once these are in, run C12a, C12b and C12d under the amended rule as declared. If one of them
misses on the increment, that miss belongs to X143 and is fixed in this row.
