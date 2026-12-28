# X347 check of the independent plan review, repeat

Checked: plan rev 5 at `cf99577d`, against the library at `e59fdeb8`. The report is `independent-plan-review-repeat.md` at `b33dafa8`. "Today" is the shipped code. "Repair" is `evidence-review/fix.patch`. "Rev 5" is the repair with the shared support check of code item 8, made by `evidence-review/guard.py`. All three are prototypes or shipped code, and none is a reviewed change.

**Recommendation: put the sentences below into the plan, then lift the hold.** No finding is a blocker. The refusal after a full node stays as rev 5 has it. The policy arm is a real gap in the text, and the repair the report proposes needs one correction.

| finding | their rating | verdict | checked severity | new or older | must close before code |
| --- | --- | --- | --- | --- | --- |
| B4a the refusal discards a valid fit after a full node | major | partly confirmed: the numbers are right, the refusal is the consistent rule | minor | the refusal is older for removed rows, new for rows of weight 0 | no, a sentence |
| B4b a policy arm with no weighted row | major | confirmed | **major** | older, on every route tried | **yes, by the sentences below** |
| B2 T7 does not test the projection alone | minor | confirmed | minor | new, a test | no, a sentence |
| B3 T10 needs its level, and the reason is too narrow | minor | confirmed | minor | new, a test and a text | no, a sentence |

## B4a. Weight-0 survivors of a full node

`full_node.py`: 400 rows, 200 followers of the rule, 180 of them of weight 1 who all fail at visit 1, and 20 survivors of weight 0. The fit asks for horizons 1 and 2.

| fit | rule, horizon 1 | rule, horizon 2 | control, horizons 1 and 2 |
| --- | --- | --- | --- |
| today, hazard, rows kept | **.9995 (.99945 to .99955)** | 1.0000 (1.0000 to 1.0000) | .5955 and .7272 |
| today, iterated mean, rows kept | 1, withheld | 1, withheld | .5745 and .7271 |
| today, both models, rows removed | `IndexError` | `IndexError` | none |
| today, both models, the same with a static arm, rows removed | refused | refused | none |
| repair, hazard, rows kept | 1, withheld | 1, withheld | .5745 and .7128 |
| repair, both models, rows removed | `IndexError` | `IndexError` | none |
| rev 5, both models, rows kept or removed | refused | refused | none |
| rev 5, both models, horizon 1 only, kept or removed | 1, withheld | not asked | .5745 at horizon 1 |
| every version, control-only fit, kept or removed | none | none | .5745 and .7128 (hazard), .7271 at horizon 2 (iterated mean) |

The report is right on the facts. The value 1 is a valid limit, and the control beside it equals the control-only fit. Rev 5 therefore refuses a fit that the repair, and today's iterated mean, answer correctly.

It is still the right rule for this row.

- **The two first fits must agree, and only the refusal makes them agree here.** A row of weight 0 carries no information. The sample without those rows is refused today for a static arm, with a message written for this case: all units on this regimen "had already had the event, so the risk set is empty rather than unsupported: the curve is estimable only up to a horizon before 2". For a rule the same refusal is meant, but a fault in its hint raises an `IndexError` first.
- **The report's repair would make the answer depend on rows that count for nothing.** With 20 rows of weight 0 the fit would answer. Without them it would be refused.
- **Today the weight-0 rows leak into the result.** In the iterated mean, changing only their outcome at visit 2 changes the status of horizon 2 from `separated_score_plugin` to `out_of_range_plugin`, and the diagnostic standard error from 0 to .00995.
- **The loss is small and has a way out.** The rule at horizon 2 has no interval in any version. The horizon-1 fit gives everything there is on the rule, and the control-only fit gives the control at horizon 2.

The other consistent rule is to carry the incidence forward after a full node, for rows of weight 0 and for removed rows alike. It is sound, because nobody is left at risk. But it replaces a deliberate refusal of static arms on both survival models, and the iterated mean needs a value for a node with no row. That is a change of scope and not a repair of this row. If the owner wants it, it is a row of its own.

**Smallest change:** the refusal stays, and the plan says why and what the user can do. The hint must count rows of positive weight, or the message calls the sample "not supported" without the reason.

## B4b. A policy arm with no weighted row

`policy_arm.py`: 200 untreated rows of weight 1 with risk .2, 200 treated rows of weight 0, and a policy that treats with probability .9.

| case | today and repair | rev 5, first check only | rev 5, both checks |
| --- | --- | --- | --- |
| hazard, iterative | .0205 (.0119 to .0351) | the same | refused |
| hazard, iterative, beside a control | .9195 (.9077 to .9300) | the same | refused |
| hazard, one step | .0207 (.0121 to .0352) | the same | refused |
| iterated mean | .2000 (.1891 to .2113) | the same | refused |
| the same with five folds, all three | intervals as narrow | the same | refused, and the message names the training fold |
| one treated row of weight 1, in sample | fitted | fitted | fitted, the same to the last digit |
| one treated row of weight 1, five folds | .9200 (.9079 to .9307) on the hazard fit | the same | refused: one training complement has no weighted treated row |

- **It is an existing fault, on every model.** The hazard value moves from .02 to .92 with the regimens beside it, so it is only the point where the walk stops. The iterated mean predicts the treated from the untreated. The mean of an outcome that is not survival (.2000, .1891 to .2113) and the fit with a covariate after baseline (the same numbers) show it too (`routes_mean.py`).
- **Rev 5 does not cover it.** Item 7 speaks of a regimen "with no follower of positive weight". This policy has 200 of them. Item 8 names `_require_regimen_followers` only.
- **The mask closes it, if it is applied to both sets of rows that the check reads.** `_check_policy_arm_support` asks which levels the policy gives to units *at risk*, and then looks for a *fitted* row at each. Masking only the fitted rows, as the report words it, refuses a valid fit. When only rows of weight 0 are given arm 1 by the policy, today gives .1955 (.1170 to .3083), and the fit without those rows gives .1955 (.1169 to .3084). With one mask the first is refused. With both masks it is kept unchanged.
- **Static and rule plans.** A static arm of weight-0 rows is refused by the first check, in sample and with folds (today .5 (.5 to .5), or a `LinAlgError`). A rule whose treated followers all have weight 0 but whose untreated followers do not is fitted, before and after, and equals the fit without those rows (.2000, .1527 to .2575). The arm check does not read rules, and this row leaves that as it is.

**Ordinary weighted fits are not refused** (`ordinary.py`, a static pair, a rule and a policy in one fit, 30% of the weights 0, both models, in sample and with four folds).

| samples | result with both checks, against the repair |
| --- | --- |
| 38 samples of 40 or 200 rows, 152 fits with the rows kept | none refused, every estimate, standard error and interval bit-identical |
| 30 samples of 24 rows with 8% treated, in sample | 12 refused on each model, exactly the 12 that are refused when the rows are removed, for the same regimen. The other 18 are bit-identical |

255 existing tests in seven modules pass with the check in place and the limit rule switched off (terminal support, policy nodes, replicate weights, weighted estimands, degenerate weights, few clusters, mixed nodes).

## The two test minors

- **B2, T7** (`minors.py`). Confirmed. On the report's law the result is .8000 and .8200 with the exclusion and without it, because the kept state already puts the later horizon above the earlier one. The mutation "leave the excluded level in the projection" would therefore pass T7. On two given levels, .80 and an excluded .55, the exclusion returns .80 and .80, and without it both become .675.
- **B3, T10** (`minors.py`). Confirmed. With 40 draws the 95% critical value is order statistic 39, so two draws with a standard error of 0 already leave no band. The hand example of rev 5 holds at 90% (rank 37, value 39 with two such draws, none with 20). At 95% it holds with one such draw (value 40). The reason "lost every event" is too narrow, because a standard error of 0 also comes from a node where everybody has the event.

## Replacement sentences

1. **Section 1, item 7.** Replace "**Support is counted in rows of positive weight** (B4), on both survival models and for every regimen kind." with:
   "**Support is counted in rows of positive weight** (B4), for every regimen kind and in every longitudinal fit that uses the shared support checks: both survival models, and the mean of an outcome that is not survival. A stochastic policy is also refused when it gives positive probability, on a row at risk of positive weight, to a treatment level that no follower of positive weight received at that node. This holds in each training complement as well."
2. **Section 1, item 7.** Replace "The refusal also holds after a node at which every weighted follower failed, as it does today when no row is left." with:
   "The refusal also holds after a node at which every weighted follower failed, as it does today for a static arm when no row is left. Rows of weight 0 carry no information, so the fit with them and the fit without them must give the same answer. The message says that the risk set is empty because every follower of positive weight had the event, and that the curve is estimable up to an earlier horizon. The user can ask for that horizon, or fit the other regimens alone. Carrying the limit forward for both kinds of sample would be sound, but it replaces a deliberate refusal and is not part of this row."
3. **Section 3, item 8.** Replace "`_require_regimen_followers` (`sequential:3783`) is the shared check of both survival models and of every training complement. Its callers pass the training rows of positive observation weight." with:
   "`_require_regimen_followers` (`sequential:3783`) and `_check_policy_arm_support` (`sequential:3744`) are the shared checks of every sequential fit and of every training complement. Both read only rows of positive observation weight. In the second this applies to the rows at risk, whose policy probability it reads, and to the fitted rows. Masking the fitted rows alone would refuse a valid fit in which only rows of weight 0 are given the level. The mask is applied inside the two functions, so that the preflight, the recursion and the replicate refits (`frequency.py:536`) cannot differ. `_risk_set_hint` (`sequential:6842`) counts the same rows. With observation weights the messages say 'of positive weight'."
4. **Section 2a, question 2.** Add the table row:
   "| a policy level that only rows of weight 0 received | a tight interval from no data, on every model | refused: T15 |"
5. **T7.** Add: "`_project_fits` on two given levels, an ordinary .80 and an excluded .55, returns .80 and .80 and leaves the ordinary curve unchanged. With the excluded level in the projection both are .675."
   The mutation "leave the excluded level in the projection" belongs to this assertion.
6. **T10.** Replace "A hand example of 40 draws, 2 of them with a standard error of 0, gives the critical value and 40 draws read; with 20 there is no band, and the reason is stated." with:
   "A hand example has 40 draws with deviations 1 to 40 and standard errors of 1, the first of them then set to 0. At 90% the rank is 37: with 2 zeros the critical value is 39, with 20 there is no band. At 95% the rank is 39: with 1 zero the critical value is 40, with 2 there is no band. Each case reads 40 draws, and a missing band states its reason."
7. **Section 3, item 10.** Replace the reason "too many draws lost every event of an estimate" with "too many draws have a standard error of 0 for an estimate".
8. **T15.** Add: "The sample with weight-0 survivors of a full node and the sample without them raise the same refusal, and both give 1, withheld, at horizon 1 alone. A policy with probability .9 on a level that only rows of weight 0 received is refused on both survival models and for a mean outcome, in sample and with five folds. With one weighted row at that level the in-sample fit is unchanged and the five-fold fit is refused. When only rows of weight 0 are given the level by the policy, the fit is unchanged. A weighted sample with 30% zeros and support in every arm is bit-identical to the code before the change." Add the mutations "mask the followers only", "mask the fitted rows of the arm check only".

## What the report did not mention

- **The mean of an outcome that is not survival has the same policy-arm fault.** Sentence 1 covers it, and the release note of section 7 must say "some weighted samples are now refused in every longitudinal fit with these checks" in place of "on both survival models".
- **Minor, older, not for this row.** The iterated mean decides that a node is constant from all rows, those of weight 0 too. A weight-0 follower with the other outcome gives 4e-13 with `separated_score_plugin` in place of 0 with `out_of_range_plugin` (`constant.py`). Both are withheld. A test that compares the two models at a limit must not contain such a row.

## Is the plan ready for code?

**Yes, once the eight changes are in the plan.** The hold rests on B2, the only confirmed blocker. The repeat found its repair sound, and this check found nothing against that. B3 is closed the same way. No finding of the repeat is a blocker, so the hold can be lifted.

**One point needs the coordinator's word.** `guide/early-challenge.md` asks for a repeat when a fix changes a refusal, and sentences 1 and 3 add one. Read to the letter, a further repeat of that single refusal is due. I recommend against holding the code for it. Item 7 of rev 5 already had the principle, the reviewer proposed the repair, and it was tried here on every model with its correction. The independent review of the finished change should be asked to read this refusal by name.
