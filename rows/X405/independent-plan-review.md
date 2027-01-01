# X405: independent review of plan rev 1

**Verdict: amend, then implement.** 0 blockers, 1 major, 6 minors. The plan read is rev 1 at `76d4341e`. The code was checked at
cleverly-tmle `810f4aeb` (the plan's base `0f6148eb` plus 42 commits, none of which edits the two learned-rule studies).

Free to build now: the reader, the `withheld` column, the four-cluster repair, the registry smoke and the serialization test. The verdict
functions wait for the amendment to finding 1, because it changes a decision rule.

The scripts are in [independent-review/](independent-review/), all seeded. Run them with cleverly-tmle's `src` and root on
`PYTHONPATH`, and one numerical thread.

## Major

**1. A withheld interval helps the gates that ask for low coverage.** Section 2 scores a withheld draw as a miss in every cell and keeps
every verdict formula. A miss is the strict reading for a floor. It is the lenient one for the two kinds of gate that read the
*upper* end of coverage:

- the controls of `term_necessity` (curve alone) and `allowance_necessity`, which must cover less than .92
- the ceiling of .98 in `settled_calibration` and `regret_coverage`

Withholding alone can then make a control succeed, or hide an interval that is too wide. The plan sees the first
case ("if suppression alone could explain a red-side control's apparent success, flag it in diagnosis") and leaves the verdict as it is. A
green gate gets no diagnosis. `gate.py` puts seeded rows through the studies' own `row_passes`, 200 runs a line:

| gate, at the declared draws | withheld | coverage of shown intervals | passes under the plan | passes with the fix |
| --- | ---: | ---: | ---: | ---: |
| F curve alone, must be below .92 | .8% | .925 | .17 | .00 |
| R without the allowance, must be below .92 | 2% | .927 | .92 | .00 |
| F settled, must be at most .98 | 1% | .985 | .64 | .00 |
| R `covariates_10_500_rows`, must be at most .98 | 1% | .985 | .66 | .00 |

Every line passes 0 times in 200 when nothing is withheld, so each pass comes from the withheld draws alone. The rates tried are those the screen met at 500
rows (.8%) and in `levels` and `strata` (1.5 to 2%).

It also contradicts how the framework treats a *lost* draw: `proportion_clause` (evidence/property_failures.py) tries every split of
the lost draws, all covered included, so a failed fit counts against a control. A withheld interval would count for it.

*How often today:* not seen. The committed controls lie well below .92 (upper ends .851 to .901), and no draw of the cells concerned was
withheld: 0 of 150 in `no_effect` (the plan's screen), and here 0 of 181 in `covariates_20` and 0 of 253 in
`covariates_10_500_rows`. It is major because the rule is being fixed now for runs not yet seen, and a control exists to catch the unexpected case.

*Smallest fix, tried in `gate.py`:* a floor reads delivered coverage H/N, as planned. An upper bound reads the coverage of shown intervals,
H/(N−W), with its own exact 99% interval. The repository already does this: `asymmetric_wald_properties.py`, `leg_passes`, reads "lower leg over
the requested, upper over shown". What follows:

- Publish the shown interval's upper end (for example `shown_ci_upper`) for both studies, and read it in both `row_passes`.
- Read the same number in the matching clauses of `PROPERTY_RULES` (the two `below_judge` clauses, and the upper half of the `band_judge` clauses), with lost draws still tried
  both ways. Otherwise the failure accounting and the verdict disagree.
- With W = 0, or with no `withheld` column, the two readings are the same number, so every committed verdict stays. Test that.
- With no shown interval, the upper bound fails.
- Add the test that would have caught this: a control with shown coverage above .92 and enough withheld draws to bring H/N below it must fail.

## Minor

**2. Say what the declared sizes no longer promise.** The design tests hold the sizes to a joint pass probability of .90, from pilots
in which nothing was withheld. Under the new reading `fold_targeting` is expected at .8836 with a lower end of .8794, so F as declared will be red. The plan's choice to keep the gate
is right. The module prose and the reference page should say that a rerun is expected to be red in that cell, so nobody
launches one hoping for green.

**3. SE ratio: also print it over shown draws.** The plan keeps the plug-in SE of withheld draws in the gated ratio. That is harmless here:
`ratio.py` moves no ratio by more than .003 (fold targeting .9826 on all 600, .9810 on the 564 shown). But a reader is never given
those SEs, and `few_cluster_rule(shown_only=True)` reads shown draws. Keep the gate, and publish the shown ratio beside it.

**4. Other learned-rule runners have the same stop.** 17 other readers under `tests/studies/` raise the same "rule L4" error on a non-finite interval or SE. "Their declared modules
do not reach the F/R readers" is true but does not say that. I found none that stops today: 0 of 449 draws of
`learned-rule-cvtmle-boundary`, 0 of 144 of `learned-rule-strata`, 0 of 75 of `learned-rule-intermediate` (`sib.py`, `bd.py`). They stay out of scope. Say so in
section 5, and make the helper one that they can call later.

**5. Other withheld statuses still stop the run. Keep that, and say why.** `constant_arm_cell_plugin` and `out_of_range_plugin` also have no
limits (`UNREPORTED_INTERVAL_STATUSES`), and setting every treated outcome to 1 gives the first one (`limits.py`). At 500 rows or more under these laws it does not
occur, so a stop means a broken law. One sentence in the helper's docstring is enough.

**6. State the limit of the smoke test.** It runs the first key of each record. The four-cluster refusal was found only because J = 4 comes first in
that grid; a cell that always refuses further down would pass. Say so in the module docstring. Where a record's grid varies the fold or cluster count, take the key with
the fewest.

**7. Rebuild the counts at the build's base.** Main now registers 251 studies (`thin-node-supplement` is new), and X353 and X369 changed longitudinal refusals. I ran 26 longitudinal
runners there, the new one included, and all return rows (`sweep.py`). The rest were not rerun.

## The points the author asked about

- **Reading a withheld interval as a miss for its own parameter:** agreed for every floor. I derived it first from the question each study asks: how often
  the procedure, run on a new sample, gives an interval that holds the target. Conditioning on being shown changes the population. The upper bounds are finding 1.
- **3 against 4 withheld regret draws:** 3 of 328 confirmed at `810f4aeb`, scikit-learn 1.9.1: draws 16, 77 and 195, all three parameters each
  (`r328.py`). The fourth has no recorded id and changes no verdict. Keep the plan's wording.
- **The four-cluster repair:** confirmed and in scope as an incidental defect. Both J = 4 workers raise `MethodConfigurationError` on main. With the
  guard each returns 15 rows, J = 5 stays at .363693 and .397082, and the library's floor is restored after each fit (`four.py`).
- **The torch runner:** the plan's route is right. `_fit_keys` fits all arms before it reaches the intercepted loop, so the smoke must call the full
  generator with `budget=1`. The range of 158 to 960 core-seconds follows from the pilot's record. I have no torch here, so its time on CI is unverified and must be
  measured before the merge, as the plan says.

## Claims checked

| claim | verdict |
| --- | --- |
| The three refuter runners convert sets since X368 | taken from the plan's own run, not rerun |
| Both learned-rule readers stop with the L4 error | true, `_learned_rule_fold_covariance_law.py:590`, `_learned_rule_optimal_regret_law.py:273` |
| The primary schema accepts missing limits as a miss | true, `evidence/schema.py:159-181` |
| The row check needs a numeric `withheld` of 1 | true, `evidence/replication.py:184-201` |
| `control_row` would credit a symmetric interval | true, `evidence/properties.py`; overriding it last is needed |
| Withholding is per parameter, not per draw | true; one altered frame withholds only the three `w2_1` readings (`limits.py`) |
| No support label is at stake | true, P11 and P12 have no row |
| The smoke fits the CI budget | plausible: 1,117 s against about 38,700 for the `once` tier, longest case 182 s against 1,500 |
| No study reruns | agreed: neither rerun reason holds |

Inputs of my own that the plan does not name: 901 zero weights, 5 events in 2,000 rows, a treated arm with one outcome value, a stratum's arm with one
outcome value, 30 clusters, and 197 draws over the nine `coverage_limits` settings, which no screen had fitted. None breaks the reader's rule.

## Second reading: the amendment (rev 2, at `c87de917`), 2027-01-01

**Verdict: clear. Free to build.** 0 blockers, 0 majors, 2 notes for the build. All seven findings are answered. Only the amendment was read.

- **Finding 1 is repaired in both verdict paths.** Floors read delivered hits, upper bounds read shown hits, in `row_passes` and in the four wrapped clauses. I checked the loss
  accounting by brute force, letting each lost draw be a shown hit, a shown miss or a withheld interval: the plan's two binding
  ends are the worst case in 300 of 300 random cells (`independent-review/amend.py`). The same script gives every exact limit in sections 2 and 4 to six places.
- **The selective case** (hiding 160 hits moves an upper end from .920093 to .918455) is stated honestly. It needs a cell within .002 of its bound, and no rule on observed draws
  removes it. Reporting W and both rates on green rows is the right answer.
- **The recount that the author could not do is done.** From the committed raw rows, the withheld counts and lost hits are 36 and 33 in fold targeting, 8 and 8, 4 and 4 in `levels`,
  2 and 2, 6 and 6, 3 and 3 in `strata`, and 19 with 17, 15 and 19 at 500 rows. All nine projections match `projection.csv`.

Notes for the build, no further round needed:

1. **Three cells are expected red, not one.** The plan's own projection also puts two `strata` values below .92: W2 = 0 at .9166 and W2 = 1 at .9197. The
   declaration and the reference page should name them beside `fold_targeting` (.8794). They are scenarios, as the plan says.
2. **Keep the smoke's selectors few.** Write one only for a module whose grid varies the fold or cluster count, and use the first key everywhere else.
