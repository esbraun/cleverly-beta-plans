# X151-F1 plan rev 6, narrow repeat review 4 (section 4a and its effect on section 8)

**Verdict: approve with fixes.** The selection is faithful to the pre-registered rule and the
decisions, and raising the `Krho_ik - 1` witness's R is legitimate. Two restating errors and three
gaps in section 8 must be fixed before the declaration.

What was checked:

- **Selection procedure.** `d2/decisions.json` is `{"a": "i", "b": "lead", "c": "both"}`. Between
  RUN `f66e5f82` and `60911f8c`, the only changes under `d2/` are the shard results, the shard
  logs, the brief and declaration RUN pointers, design-review-1 and `decisions.json`. No `.py`
  file changed. The output was committed after the three decision commits (`e94188b`).
- **Numbers.** The verdict row, the scores (56 and 55), the rule-1 figures, the F3 and today
  failures (4 and 74), the controls, the `ct_geom_J50`, `iid_giant0.3`, `re+_fewlarge`,
  `re+_equal100`, `ct_equal40` and (D-f) readings, and the G4 block all match
  `d2_select-output.txt`, except as noted below.
- **Rule changes.** No rule, threshold, cell or margin was changed.
- **Witness probabilities.** My own simulation draws 400,000 times from Jeffreys Beta(3696.5,
  304.5), then a binomial at R, and fires on the 99% two-sided Clopper-Pearson interval as
  `d2_select.cp` computes it. It gives 0.882 at R = 4,000, 0.775 at 8,000, 0.862 at 12,000, 0.903
  at 16,000, 0.925 at 20,000 and 0.941 at 24,000. These confirm 0.88, 0.77 and 0.90. The stated
  0.93 is 0.925. At R = 20,000 the upper-end clause carries the whole fire (the lower-end clause
  alone gives 0.58). At a true coverage of 0.924 the power is 1.00.
- **Legitimacy of raising R.** Section 8 says, verbatim, "the declaration raises the witness's R
  or moves the mutation to the unit witness". Raising R adds information and moves no threshold.
  The mutation's coverage is below 0.935 with posterior probability about 0.995, so firing is the
  correct outcome. Keeping the library-fit witness is the better of the two permitted options, and
  section 7's unit witness exists anyway. This is not gaming.

## Findings

1. **Major: one (D-c) reading is missing.** Section 4a says "four (D-c) readings" but lists three.
   It omits `ctk12_equal40` ATE: "2a: today's reading, owned by X151-F6 (D-c) | 0.980 (0.974,
   0.985) | 1.172 (1.138, 1.206)" (D2 table, lead, `ctk12_equal40` ate row). Under decision (c)
   this reading ships `supported` with an SE about 17% too large. That is outside every range the
   plan publishes: the "7% to 14%" of section 10 and decision (c), and G1's "conservative, by up to
   about 10%".

   **Fix:**
   - Add `ctk12_equal40` ATE (1.172, X151-F6) to the (D-c) bullet.
   - Change the X151-F6 range in section 10 and decision (c) to "7% to 17% (D2, `ctk12_equal40`)".
   - Have the docs line name 12 treated clusters of 40.

2. **Major: section 8 was not updated to match 4a.** Section 8's G4 table still gives
   `Krho_ik - 1` at R = 4,000 with power "from D2", and the `Tw`-label row at R "from D2". Sizing
   still runs every fixed-size cell at 4,000, and the cost line is unchanged. Section 4a gives the
   `Tw` witness "the cell's R (at least 8,000)", but section 8's sizing gives lognormal sigma 1 at
   J = 30 an R of 4,400. At 4,400 the `Tw` witness's power is 0.75 by section 8's own row.

   **Fix:** edit section 8 directly.
   - `ltmle_re+_ltmle5` runs at R = 20,000 for all of its readings, the lead's calibration reading
     included.
   - `re_lnorm1_J30` runs at R = 8,000.
   - Restate both powers as "0.92 to 0.93 (D2 predictive)" and "at least 0.96".
   - Add 16,000 LTMLE fits (about 0.6 core-hours) to the cost.
   - Declare that boundary replicates at the LTMLE witness, 36 of 4,000 in D2, are handled as D2
     handled them.

3. **Major: the derived R values are deferred, against section 4.** Section 4 says that "section
   8's derived R go into plan rev 6". Rev 6 says only that they "come from D2's supported shares by
   section 8's rule". Two shares sit on section 8's "at least half" switch between a calibration
   reading and a safety reading: `re_lnorm1_J30` EY1 and EY0 (0.500) and `iid_lnorm1_J30` EY1 and
   EY0 (0.501). A registered run could flip either one.

   **Fix:**
   - Tabulate the R values now. The smallest multiple of 400 that gives 4,000 expected supported
     replicates: `iid_geom_J20` ATE (0.912), 4,400; `iid_lnorm1_J20` ATE (0.731), 5,600;
     `iid_lnorm1_J30` ATE (0.931), 4,400, and EY (0.501), 8,000; `iid_lnorm1_J50` EY (0.918),
     4,400; `iid_invN_lnorm1.5_J50` EY (0.805), 5,200; `re_lnorm1_J30` EY (0.500), 8,000.
   - List the readings below half as safety cells: `iid_lnorm1.5_J50` EY (0.331), `unif2_18` ATE
     (0.295), `ct_lnorm1_J30` and `ct+_lnorm1_J30` ATE (0.10 and 0.11), `ct_geom_J50` EY (0.063),
     and the pooled `iid_geom_J20` and `iid_lnorm1_J20` arm means.
   - Declare that the reading type is fixed by D2's share, not by the registered run's share.

4. **Major: G1 does not say how to read a fixed-size cell that is only partly supported.** Section
   8 reads two kinds of cell: a fixed-size cell "supported by design", read over all replicates,
   and a random-size cell supported at least half the time, read over its supported replicates.
   Several fixed-size cells fit neither, because random treatment moves the label:
   - `ct_equal40` EY1 and EY0 (share 0.914);
   - `cv_fewlarge` ATE (0.817);
   - `cvp_equal12x15` ATE (0.990).

   D2 read these under 2(b). The X151-F6 closure in 4a ("once the registered study reads the
   same") depends on this undefined reading.

   **Fix:**
   - A cell supported in at least 95% of replicates is read over all replicates, with a withheld
     replicate counting as not covering.
   - A cell supported in at least half and under 95% is read over its supported replicates, with
     the `1/sd(z)` ratio, as 2(b) read it.
   - Below half, the cell is a safety cell.

   Name `cv_fewlarge` ATE in the family-probability recomputation. It reads 1.083 (1.046, 1.123),
   V3 differs from today's there so (D-c) cannot absorb it, and it reads red on the conservative
   side with probability about 0.2 at a 4,000-supported R.

5. **Minor: state the X151-F6 claim with what D2 adds.** The claim is justified as far as it goes.
   Under the lead, both of `ct_equal40`'s arm means clear the finding's bar over their supported
   replicates: EY1 0.945 (0.934, 0.954) and EY0 0.954 (0.944, 0.962). The 344 relabelled draws'
   plug-in covers 0.942 and 0.974. Under today's rule, though, D2 moves the failure to EY1:
   0.925 (0.914, 0.936) fails, while EY0 reads 0.937 (0.926, 0.946). X151-F6 has no closing
   condition beyond its "Next", and its undiagnosed point ("coverage does not rise with the SE")
   remains.

   **Fix:**
   - Say that the today-rule failure replicates on fresh seeds, on EY1.
   - Make the severity downgrade a proposed disposition edit to X151-F6, made after the registered
     study, not a decision of this plan.
   - Update section 10's "EY0 covers 0.925" to cite D1 and D2.

6. **Minor: the X151-F4 and F5 split is justified, but the plan it points to does not exist.**
   F5's own "Next" puts the mechanism on an unclustered design and requires a floor study. F4's
   "Next" requires a variance correction or a docs statement. F1 closes neither. D2 adds that,
   under the lead, `iid_mix30` ATE 0.918 (0.906, 0.929) and EY1 0.910 (0.898, 0.922) are
   `supported` intervals below F5's 0.92 bar, so F5 must keep blocking the release after F1
   merges. `rows/X151/fixes/F5/` does not exist.

   **Fix:**
   - Write "a separate fix plan, to be opened at `fixes/F5/`", and record it in the X151 fix table.
   - In the PR body, state that F1 leaves `supported` intervals that fail F5's bar.
   - In the ATT list, add `ct_geom_J50` (0.952, supported share 0.063). The range does not change.

7. **Minor: wording and number corrections.**
   - "3.2% supported" is EY1's share. EY0's is 3.0% (G4 block, `re_lnorm1_J30/ey0`).
   - "0.93 at 20,000" should read 0.925. The margin over 0.90 is thin. R = 24,000 gives 0.94 for
     about 0.1 more core-hours. That is optional, and the choice must be fixed in the declaration
     before the run.
   - "the plug-in on the rest covers 0.952 and 0.949" is in the order EY0, EY1. Say so.

8. **Minor: G1's `re+_fewlarge` text is stale.** It says that `re+_fewlarge` "publishes as" a
   conservative reading. D2 reads it as calibrated: 1.046 (1.028, 1.065), coverage 0.986.

   **Fix:** say that it publishes as calibrated or conservative, with the wide-interval line in
   either case. Also say how `ct_geom_J50` EY0 is read again: as a safety cell at R = 4,000, with
   about 250 supported replicates.

**Nothing in rev 6 needs to change sections 5 to 7.** The selected rule is rev 5.1's lead,
unchanged.

## Remediation (rev 6, same day)

All eight findings applied in section 4a ("Section 8 inputs fixed by D2" now carries the derived R,
the safety cells, the reading-type rule fixed by D2's share and the partly supported fixed-size
reading; `ctk12_equal40` added as a fourth (D-c) reading and the X151-F6 range widened to 7% to 17%
in section 10; X151-F6 downgrade made a post-study findings edit; `fixes/F5/` marked "to be
opened"; the `Krho_ik - 1` witness raised to R = 24,000 (0.94) with boundary replicates declared as
not covering). Section 8's own text is superseded where 4a differs, which 4a states.

## Re-review

**Verdict: not clean.** Findings 2, 5, 7 and 8 are resolved. Section 8's superseded text is
covered by 4a's statement, and every 4a number checked matches `d2_select-output.txt`: 3.2% and
3.0%, 1.172 (1.138, 1.206), 0.980, the shares 0.500 and 0.501 (both at least half: 8,005 of
16,000 and about 1,002 of 2,000), 36 boundary replicates, the 0.925 and 0.94 powers, and the
EY0/EY1 order. Findings 1, 3, 4 and 6 are partly resolved. The remediation adds one major error
(R1).

1. **Major (new): the 95% "over all replicates" rule changes D2 verdicts at random-size cells.**
   4a applies it to every reading. At a random-size cell the unsupported replicates are
   `few_cluster_plugin`, not withheld. If they count as not covering,
   `ltmle_iid_lnorm1_J30` ATE (share 0.961, 0.957 over supported) reads about 0.920 with a 99%
   lower end near 0.904. `ltmle_re_lnorm1_J30` ATE (0.965, 0.965) reads about 0.931, lower end
   near 0.916. Both pass in D2 and would fail. If they are counted with their plug-in intervals,
   the reading mixes labels and the SE ratio has no definition. `iid_lnorm1_J50` ATE (0.988) and
   `jk1_iid_lnorm1_J60` (0.990) fall under the same rule.
   **Fix:** limit the 95% rule to fixed-size cells. There a replicate that is not `supported`
   counts as not covering and is left out of the SE ratio (`cvp_equal12x15` ATE: 0.948, lower end
   about 0.935, still a pass). A random-size cell supported in at least half its replicates stays
   on its supported replicates with `1/sd(z)`, whatever its share.

2. **Major: the random-size R list is incomplete, and the safety bullet's flat R = 4,000
   contradicts it for two cells.** The list is missing:
   - `iid_lnorm1.5_J50` ATE (0.764): 5,600, the value section 8 already gives;
   - `ct_geom_J50` ATE (0.933): 4,400;
   - the LTMLE and JK1 lognormal cells at 4,400: `ltmle_iid_lnorm1_J30` (0.961, 0.931),
     `ltmle_re_lnorm1_J30` (0.965, 0.945, 0.986) and `jk1_iid_lnorm1_J60` (0.990).

   **Fix:** add these readings. In the safety bullet, write "R = 4,000 unless another reading of
   the cell needs more", and give `iid_lnorm1.5_J50` as 5,600 and `ct_geom_J50` as 4,400 (about
   280 supported arm-mean replicates).

3. **Minor (finding 1 remainder):** decision (c) still says "7% to 14% too large under
   cluster-level treatment at 40 clusters". **Fix:** "7% to 17% (1.17 at 12 treated clusters of
   40, `ctk12_equal40`, D2)". In section 10, also say "12 treated clusters of 40" in words.

4. **Minor (finding 6 remainder):** TRACKER row 1b still groups X151-F5 with F1, and step 12
   does not require the PR-body sentence. **Fix:** say "to be added" in 4a, or edit the fix table
   now. Add to step 12: "the PR body states that F1 leaves `supported` intervals below X151-F5's
   bar (`iid_mix30` ATE 0.918, EY1 0.910)".

5. **Minor:** "about 0.7 core-hours of LTMLE fits (20,000 more ...)" does not say whether 0.7 is
   the cost of the 20,000 added fits or of all 24,000. **Fix:** state the added cost for the
   20,000 fits, and add it to section 8's total.

## Re-review remediation

Items 1 to 5 applied: the 95% all-replicates reading is for fixed-size cells only (a replicate not
supported counts as not covering, out of the SE ratio), random-size cells stay on supported
replicates with `1/sd(z)`; the missing random-size R added and the safety line qualified; decision
(c) and section 10 say 7% to 17% with "12 treated clusters of 40"; row 1b split marked "to be"; PR
body line added to step 12; the added LTMLE cost stated (about 0.6 core-hours).

## Confirmation

**Verdict: clean.** All five re-review items are applied, and none adds a blocker or major error.

1. The 95% all-replicates reading now covers fixed-size cells only. A replicate that is not
   supported counts as not covering and is left out of the SE ratio. Random-size cells stay on
   their supported replicates with `1/sd(z)` at any share. `cvp_equal12x15` (0.990) is read over
   all replicates.
2. The R list is complete. Every R checks against D2's lead shares:
   0.764 gives 5,600; 0.933, 0.961, 0.931, 0.965, 0.939 and 0.990 give 4,400; 0.501 gives 8,000.
   280 supported for `ct_geom_J50` is 0.063 × 4,400. The safety line carries the qualifier.
3. Decision (c) and section 10 now read "7% to 17% (1.17 at 12 treated clusters of 40)". This
   matches `ctk12_equal40` ATE 1.172.
4. 4a says "to be split". Step 12 requires the PR-body statement. `iid_mix30` 0.918 and 0.910
   match the lead table.
5. 20,000 fits × 0.101 s is 0.56 core-hours, which the plan states as about 0.6.

Minors:

- The safety bullet does not name `iid_lnorm1.5_J50`'s 5,600 itself. The qualifier and the R list
  cover it.
- Step 12 paraphrases the PR-body sentence. The full sentence is in 4a.
- `ltmle_re_lnorm1_J30`'s EY share is 0.939, not 0.945 as item 2 of the re-review said. The R is
  unaffected.
- Section 8's own total (line 1005) still reads "about 15". Its 4.4 core-hours for 24,000 LTMLE
  and JK1 fits is not consistent with 0.101 to 0.160 s a fit. This is older text, not part of
  this remediation.
