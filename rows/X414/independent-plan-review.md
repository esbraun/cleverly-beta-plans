# X414 independent plan review
**Verdict: amend, then implement.** 2027-01-01. Plan rev 1 at plans `7207b49c`, library `4faa773c`. 1 blocker, 4 majors, 4 minors.

The direction is right, and the library can lose more than the plan says. The registry decides no number, interval or caution. What makes this plan heavy is that it rebuilds the registry's decisions in new predicates and copies its evidence by token. Neither is needed.

## The two questions

**The exported status.** X413 settles it ([answer 7](../X413/build-answers-3.md)): every shown interval exports `influence_curve`, and the bootstrap column of a clustered point fit gets one line for all kinds. The 117 point floors can then go here.

**The 628 longitudinal floors. Do not keep them.** 616 of the 628 effective floors are 40, which is the default, and they mark intervals that cover. In 6,380 simulated fits of 8 panel designs, rows without another caution cover 0.941 from 20 clusters on, the line that point estimates use. [X418's review](../X418/independent-plan-review.md) asks for one line of 20 for every clustered fit, with one confirming study. This row then deletes the table (finding 3).

## What was checked

| claim | result |
| --- | --- |
| the registry changes no number | confirmed. All 253 kinds (21 refused, 784 estimates) were refitted with one empty record on every estimate. Estimates, variances, intervals, p-values, statuses, reference df, cautions, bootstrap limits, bands and refusals are equal. 27 kinds lose one `OutcomeTailWarning`, which X413 removes ([blank.py](evidence/plan-review/blank.py)). The classifier itself still ran in this check, so the live inputs of §1 (score verdicts, warnings, `below_floor`) still have to move first, as the plan says |
| the point floors change no number | confirmed at 8, 10, 14, 25 and 39 clusters ([floors.txt](evidence/plan-review/floors.txt)) |
| the sensitivity readers are complete | no. `sensitivity/marginal.py` is missing (finding 4) |
| the replay would show a lost reading | no (finding 2) |
| corrected figures of §7 | X211, X222, X232, X235, X243 and the stratified V=2 cell agree with the committed CSVs |
| the 0.944 that §7 declines to publish | no source found here either. Leave it out |

Not rerun here: `probes/evidence.py`, which needs the full study data, the census, the full replay, and the probes `readers` and `oracle`.

## Findings

**1. Blocker. §2 items 2 to 4 rebuild the classifier under another name.** They ask for "the exact successful branches of support_for" and for repeat equality "by the ordered decision branches", and then forbid a row search, a registry copy and a full classification. The predicates are not written, and §2a says their completeness is not proved. Those decisions are a lookup in rows of studies, so no such local predicates exist. The stop rule would fire at the first cut. The owner's rule already names the replacement: an interval with theory and no caution is read as it stands, whether or not a study ran. Fix:
- *Tilt between measured values, and plain bound limits.* Replace "the fit reads supported" by "the estimate supplies an interval and carries no caution". The instrument's own study row and its conditions stay as today. Over 144 fits with missing outcomes ([tilt.txt](evidence/plan-review/tilt.txt), 576 readings each):

  | reading | study row covers | licensed today | with the new rule |
  | --- | --- | --- | --- |
  | tilt 0.26, between measured values | 247 | 0 | 229 (18 carry a caution) |
  | plain bound limits | 53 | 53 | 48 (5 carry `poor_overlap`) |

  This is a deliberate change of which limits are called descriptive. No number moves. It goes into the release note, and the replay lists it.
- *Width.* Keep a small private record: the pairs (columns, events) that `same_rows` is computed from, and whether the 3-column, 34-event exception holds. `cap_tilt` reads it in today's order.
- *Repeats, learned splits and saved replays.* Delete the comparison of support records in `median_estimates`, `_split_support` and `_fitted_replay_matches`. Names, statuses, transforms, scales and numbers are still compared. None of the 21 refused kinds refuses for a support record. The unit tests reach it only with planted records (`test_oat_repeated_stack.py:269`, `test_correlated_contrast_interval.py:787`), and they go. The exception for identical policies then needs no handling.
- *Cache.* The token takes the two things the readings now use: the cautions and the width record.

With this, item 4 is one sentence, and the line "if a remaining decision needs the full classification, stop" can go.

**2. Major. The replay cannot see a lost or a new licence.** Over the 253 kinds no study row covers any of the 48 tilt targets or the 1,262 plain bound limits ([bits.txt](evidence/plan-review/bits.txt)). In 86 of the random fits only 18 of 540 bound readings are covered, and no tilt ([randoms.txt](evidence/plan-review/randoms.txt)). A build that loses every licence would pass with zero differences. Fix: add the grid of [tilt.py](evidence/plan-review/tilt.py) to the replay (two covariates, missing outcomes, n from 1,000) and require its counts of finding 1. As a control, drop the caution condition: the 18 and the 5 must come back.

**3. Major. §2 item 7 keeps a table of 628 entries that says "40" 616 times.** The entries below 40 are 5, 5, 6, 7, 7, 7, 8, 8, 8, 12, 12 and 15. No estimate, interval, reference distribution or bootstrap limit depends on any of them ([floorless.txt](../X418/evidence/plan-review/floorless.txt)). Fix: delete `_longitudinal_floors.py`, `MODEL_FLOORS`, `MODEL_ENTRY_RAISES`, the masks and the lookup, and read X418's one line (20, or 30 or 40 if its study says so) in `_readings.py:229`. The historical panel floors move to the study, as §5 does for the point floors. The cut waits for that study, and everything else can go first. The replay lists the cluster caution of panel fits as an allowed change.

**4. Major. A reader was missed: the marginal sensitivity bounds refuse by status.** `marginal_bound_refusal` (`sensitivity/marginal.py:534`) and `_withheld_status` (`:609`) refuse a fit for `few_cluster_plugin`, `few_cluster_estimand_plugin`, `unmeasured_estimand_plugin` or `sparse_arm_plugin`. All four have a shown interval. The plan's stop rule in item 6 would end the point cut here. The refusal has no ground in theory: the bounds use the t reference of the fit, and at Gamma 1 their interval is the interval of the estimate to within 0.014 per limit at 4 to 40 clusters ([marginal.txt](evidence/plan-review/marginal.txt)). Cautions never refuse. Fix: for these four statuses the bounds answer and carry the estimate's caution. A withheld interval and every other reason refuse as today, including estimated weights, replicate designs and the jackknife. List it as a visible change with a release note. Test a clustered fit at 10 and a fit with few rows: answered, with the caution. A constant arm: refused.

**5. Major. §7 copies what is already public.** The 57,549 failed rows are in the committed CSVs, and every red verdict stands with its owner in `method-evidence/red-cells.md`, which a test regenerates. Neither depends on the registry. Copying them into `.failures.txt` files and bullets gives two places for one fact, and hidden hash comments in pages are for no reader. What would be lost are the registry's own texts: 402 distinct limits (1,300 occurrences), the five shortfalls and the texts of the dispositions. Fix: place those on their pages, each once, as sentences a reader can use, and link `red-cells.md` and the CSV for the rest. A one-off script outside the docs lists each of the 402 with its page, or with the reason why it says nothing beyond the page. Keep the corrected figures of §7 and the adaptive-selective exception. Before the cut, check that `red-cells.md` holds each of the 1,073 verdicts. The one that it does not render must be named there.

**6. Minor. Green order.** Steps 3 and 4 of §8 shrink with finding 1, step 1 with finding 5. Recount the lines and the PRs.

**7. Minor. Two texts of X413 speak of supported fits** (`BETWEEN_CELLS_SENTENCE`, `PLAIN_BETWEEN_CELLS`). They change with the rule of finding 1, in the same PR.

**8. Minor. Item 6, rounding.** It is right that the caution reads the raw effective count and the reference distribution the rounded one. Say in the code why both exist.

**9. Minor. Density.** Sections 3 to 5 are lists of line numbers that go stale with the next merge. Keep the list of readers and the order of the cuts, and let the census script produce the lines.

## Next

Amend once. Only the amendment is read again. The build waits for X413's merge as planned. No study is needed: no estimate or interval changes.
