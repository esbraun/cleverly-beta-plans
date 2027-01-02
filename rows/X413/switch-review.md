# X413: review of the switch and the docs
**Not mergeable yet: one repair run, on texts and four lost findings. The numbers are right.** 2027-01-02. Read `b37aa71d` against `4c56fd8f`: the library, the changed tests, the main docs pages, and the printed output of all 253 kinds of fit ([evidence](evidence/switch-review/README.md)). The seven text changes are in. Points 1 to 4 block the merge.

## Blockers

**1. The text names treatment groups by an inner number.** With the levels "high", "low" and "placebo" the summary says "arm 0 has 6 non-events" and "so unlikely to get arm 0". Arm 0 is "high" there, the first in the alphabet, and every reader will take it for placebo ([p3.txt](evidence/switch-review/p3.txt)). The export has the same `where`. Use the label of the data (`data.arm_label`) in print and in the export. 59 of 232 kinds also print another inner name:
- `arm 1 among arm 0` (an effect among the untreated): "arm 1, for the people of arm 0", with labels.
- `ate arm`, `rr arm` in the unchecked notes: "the smaller arm".
- `ey_regimen[never], visit 2` and `cif_regimen[a1, death @ t=3], visit 2`: a person follows a plan and does not "get" an estimate. Write "people so unlikely to follow never up to visit 2".
- "rows that follow a treatment history it reads, weighted by w / prod g", "rows with a recorded treatment in an arm, weighted by w / (g P(Delta_A = 1))" and "rows in an arm at the intermediate level, weighted by w / (g P(Z = z))": "the followers of the plan", "the smaller arm among rows with a recorded treatment", "the smaller arm at that intermediate level".

**2. Four places lose a finding without a word.**
- `plotting/_forest.py:482` and `plotting/_curves.py:147` key the estimates by name. Two rows with one name keep only the last one's cautions. `forest(a["ate"], b["ate"])` and `forest(a, b)` of two fits drop all cautions of the first ([p1.txt](evidence/switch-review/p1.txt)). Let the printer take pairs, and let it tell apart rows with equal names.
- `longitudinal/_structural_summary.py:518`: the check of a structural model hands over an object without the two fields, so its note is always empty. Give the check the findings of the estimates it compares.
- `plotting/_curves.py:2003`: the same for the working-model levels of a dose plot.
- An exported record does not say that it counted non-events, or that it is a restored level. The truncation plot rebuilds its text from the export and says "arm 1 has 5 events" where the summary says "5 non-events" ([p2.txt](evidence/switch-review/p2.txt)). Add both facts to the record.

A printer that gets an object without the fields must raise an error, so that this cannot come back.

**3. Three texts are untrue, and one caution has no ground.**
- Exact event times: "the event share at this time is 36.6%. With so few, the intervals can be too narrow." The number is the share of all observed events that happened by this time. It can stand for thousands of events, and it also fires above 85%. Write for the low side: "only 37% of the observed events happened by this time. In the study, intervals this early could be too narrow (this note appears below 40%)." For the high side: "88% of the observed events happened by this time, so few people are left under observation (this note appears above 85%)." "With so few" and "check the counts of events" go there.
- Visits over follow-up in exact time (`survival/longitudinal_result.py:1124`): `few_events` fires when less than 9.2% or more than 24.4% of the people had the event. That is only the range that one study covered. [The mapping](mapping.md) gives it no caution, and the rule marks nothing because a study is missing. At 30% of 10,000 people the text would call 3,000 events few. Replace it by the count that every other route uses: fewer than 10 events of this cause by this time. This changes which estimates carry a caution and no number. The earlier reading of the counts missed it.
- A withheld estimate prints "the interval can be too narrow" and "could shift this estimate by up to about 1.4e+09 standard errors". It has no interval. 39 such estimates in 11 kinds. Print the reason for withholding and no caution. The export keeps the records.
- The refusal of the marginal bounds says "This calculation is unavailable for this fit" and then lists every caution of the fit. Name the one reason for the refusal: "needs more effective rows in the smaller arm" here. `sensitivity/marginal.py:552`.

**4. Long results print too much, and facts print twice.** The caution block has 142 lines for 30 competing-risk estimates, and 46 for a small survival fit. The median is 5.
- Every horizon and cause of one plan repeats the same overlap sentence. Group by plan and keep the worst count: "always, never: as few as 4 ...". Name at most three places per sentence, then "and 7 more", as for the estimates. Say "this note appears below 10" once per line.
- "The overlap between treatment groups could not be checked for ..." prints once per plan and contrast. One sentence: "Overlap and the effect of the limits could not be checked for this kind of treatment." Drop "No expected count exists." and "No retention by level."
- Bands, bootstrap and adjusted p-values print every caution of the table again. Print "The cautions above apply to the band too." and only what is new there. For p-values no sentence may speak of an interval.
- A dose window prints few rows twice, as `dose_few_rows` and as the caution. The plot does too. The caution stays.
- An in-sample fit with too many columns prints the warning and then `same_rows`. Keep one, with the text of the warning, because it names the cause.
- Target: no caution block above 25 lines over the 253 kinds.

## Smaller points for the same run

- The call is glued to several lines and names another estimate each time: `result.check_interval("ate")`, then `("att")`, then `("atc")`, with no verb. One last line: "To test an interval on data like yours, run result.check_interval("ate")."
- "Merge rare levels" is no advice for two arms. That was this review's own text. For two arms: "More rows in the smaller arm would help."
- "the relative standard deviation of the variance is 31.9%": "few rows carry the variance, so the variance itself could be off by about 32% (this note appears above 22%)."
- Clusters left for training in a fold read as "about 30 effective clusters decide this estimate": "as few as 30 clusters were left to fit the models in one fold."
- Incomplete inputs of a bootstrap read as "the targeting step did not finish": "the bootstrap did not finish every refit."
- "as few as 0 effective rows": "fewer than 1".
- `sensitivity/evalue.py`: "needs a eligible". `inference/sparse.py:437` still says "its support label names". `docs/user-guide/reading-output.md` still has the heading "Read the support label?": "What did the study measure?" fits its text.
- `_summary/_effect_curve.py:413`: `measurements` is always empty.

## Right as built

| what | result |
| --- | --- |
| numbers over the 253 kinds | 813 entries equal to `4c56fd8f`, influence curves included |
| fits that refuse | the same 21, with the same text |
| old label, `OutcomeTailWarning` | gone from summary, repr, frames and warnings of all kinds, except the sentence in `sparse.py` |
| 30 test modules on plots, summaries, bands and ranking | 7,539 passed. 18 stop on study rows that the lean checkout lacks |
| changed tests | read by their removed assertions: texts, columns and the old floors. No check of a number, a refusal or an interval was loosened |
| docs | the guide, the evidence rule, the invariants and the release note agree with the rule. The sentence on a binding limit is in `evidence.md` |

**Not checked:** each of the 120 docs pages word by word, the notebooks (they run again after the repair, because the texts change), and the full suite, which runs once on the final commit.

## Tests to add

One test with named levels that are not in the order of their codes. One with two rows of one name in a forest plot. One that compares the truncation plot with the summary for few non-events. One over the sweep that finds no inner name, no caution on a withheld estimate and no block above the limit.
