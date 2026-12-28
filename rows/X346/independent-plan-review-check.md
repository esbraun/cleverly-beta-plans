# X346: check of the independent plan challenge

Checked: plan rev 3 and its prototype, against the library at `45645f68`. The challenge is `independent-plan-review.md` at `5756a9e5`.
Environment: Python 3.13, NumPy 2.5.5, pandas 3.1.2, scikit-learn 1.10.0, polars 2.2.0, pyarrow 27.0.0, one BLAS thread.
"Improved prototype" is `evidence-review/fix.patch`. It is a **prototype and not a reviewed change**. Scripts are in `evidence-review/`.

**No finding is a blocker by this check. Three are majors: B2, B4 and B5. The plan's stop rule was met by the prototype, and the plan says it was not.**

| finding | their rating | verdict | checked severity | must close before code |
| --- | --- | --- | --- | --- |
| B1 an extra clone moves an unchanged fit | blocker | not a defect; the promise needs one sentence | minor | no |
| B2 the 1% stop rule is already met | blocker | confirmed, and the rule is also badly posed | major | **yes**, part B only |
| B3 a read-only array with a writable alias | blocker | confirmed | minor | no |
| B4 `refit` keeps the caller's fold labels | blocker | confirmed, point family only | major | **yes**, part B only |
| B5 `FrozenEstimator` stays shared | blocker | confirmed | major | **yes**, part B only |
| B6 polars and Arrow score columns | blocker | confirmed | minor | no |
| B7 two-phase arrays are writable | blocker | confirmed | minor | no |
| M1 replacement arrays and censoring probabilities | major | partly confirmed: the plan already covers most of it | minor | no |
| M2 the copier does not preserve the whole graph | major | partly confirmed: no number moves | minor | no |
| M3 the memo crosses threads and forks | major | partly confirmed: the sentence is wrong, the ownership holds | minor | no |
| M4 the evidence cannot establish the claims | major | partly confirmed: gaps are real, the conclusion holds when measured strictly | minor | no |

"No" means that the finding goes into the same amendment as a line of text or a test, and that part A or B may start without a further check of it.

## B1. An extra clone changes an unchanged fit

The numbers move for a learner whose constructor always draws from NumPy's global generator: 1.487068 on main, 1.48655 on the prototype (`findings.py`).

- scikit-learn's contract excludes this learner. A constructor may only store its arguments, and `clone` calls it.
- The library already clones every learner before each fit (`learners/_fitting.py`, `clone_learner`), and tells the user to keep state out of `__init__`.
- Main already gives this learner no stable number: a refit of main's own result gives 1.48655, not the 1.487068 that it fitted.
- A learner that draws only when no value is given keeps its value through a clone. It gives 1.484292 in both versions.

A copy without the constructor would carry fitted state, locks and open files, so `clone` is the right tool.

**Plan change.** In 2a.4 and in the docs: "an unchanged fit" means one whose learners follow scikit-learn's rule that a constructor only stores its arguments.

## B2. The stop rule

The rule reads: the row ends for either part when "the copy costs more than 1% of the cheapest fit in the refutation loops. Neither happened."

I timed each copy and each refit inside real calls of `refute`, five batches of 40 refits, one core (`stop_rule.py`). The range is over the batches of an undisturbed run.

| n, in-sample linear learners, plan's prototype | copy | refit | copy over refit |
| --- | --- | --- | --- |
| 200, placebo | 0.238 ms | 9.36 ms | 2.61% (2.60 to 2.64) |
| 200, subset | 0.238 ms | 8.86 ms | 2.76% (2.74 to 3.05) |
| 600, placebo | 0.243 ms | 12.51 ms | 1.98% (1.97 to 1.99) |
| 600, subset | 0.243 ms | 10.91 ms | 2.27% (2.26 to 2.36) |
| 600, five folds | 0.263 ms | 38.7 ms | about 0.7% |
| 5,000 | 0.29 ms | 34 to 45 ms | 0.65% to 0.86% |
| 50,000 | 0.35 ms | 270 to 380 ms | about 0.1% |
| 600, default library | 0.13 ms | 8 to 26 s | below 0.01% |

Over the capability-sweep kinds, one copy exceeds 1% of one refit in 99 of the 223 kinds that refit (`copy_cost_by_kind.py`). The cheapest is a natural-course mean at n = 180, which `refute` accepts: 0.194 ms of 1.71 ms, 11.4%.

**The rule is met**, under every reading of "cheapest fit" that I tried. The plan's 0.13 ms was measured with default learners, where there is nothing to clone, and no fit time stands beside it.

**The rule is also badly posed.** It names no fit, size or repeat count. Its literal reading, the cheapest fit in the library, allows about 0.015 ms, which no copy can meet. In use the cost is 0.24 ms per refit, or 0.05 s in a loop of 200. An end-to-end timing cannot see it: the loop's own runs spread by 0.4 ms or more per refit.

**What follows.** By its own words the plan ends part B as prototyped. Part A is not touched by it: its cost is about 0.01 ms for a new container at n = 600.

I recommend that the row does not end:

- The defect is a silent wrong estimate, and 0.24 ms is no harm that would outweigh it.
- The cost is the prototype's, not the idea's. Two small changes remove most of it. Plain values return at once, and `refute` holds one copy for all refits of its loop, whose results it drops. The same benchmark then reads 0.32% to 0.42% at n = 600, 0.40% to 0.57% at n = 200, with the same refutation reports to the last digit (`loops_equal.py`).
- The improved copier passes the original 1% on the ordinary benchmark. With one copy shared by all refits, 10 of the 223 kinds stay above 1%, not 99. The highest is the natural-course mean (0.038 ms of 1.55 ms, 2.4%).

**Plan change.** (a) Record in 2a.4 and in the log that rev 3's prototype met the rule, with these numbers. (b) Add the two changes to section 3. (c) State the benchmark: `refute` with placebo, noise covariate and subset, 40 refits each, n = 600, in-sample `Ridge` and `LogisticRegression`, median of five batches, one thread, and end part B above 1% there. (d) A stop rule changed after its result is a decision. The coordinator or the owner takes it and logs it; the row does not.

## B3. A read-only array with a writable alias

Confirmed: the second estimate goes from 0.675667 to 0.79653 on main and on the prototype. It needs a base array that the caller marked read-only while keeping an older writable view. An ordinary user will not meet it, but the plan promises it and the exception that causes it saves nothing.

**Plan change.** In the table of `own_copy`, a NumPy array is always copied. Add the case to test 4. With this the value stays at 0.675667.

I looked for the same flaw in part A's rule "copy when the array does not own its memory". No pandas column type that I tried got through it: NumPy, nullable, Arrow-backed, object, categorical, boolean and string columns all stay at 1.480747 after `.loc` edits (`data_backends.py`).

## B4. `refit` keeps the caller's fold labels

Confirmed: a kept result's refit goes from 1.544035 to 1.524976 after the label array is shuffled. `frozen_folds` is a documented argument of the public `TMLE.refit`.

It is one family. `TMLE`, `CTMLE` and `RieszTMLE` keep the labels. `LTMLE`, `SDR`, `IPSI`, the survival LTMLE variants, the g-formula, `BlipProjection` and `MediationTMLE` do not, because they set the folds before a decorated `fit`. I could not test `DRTMLE`, `AdaptiveIPTW`, `StructuralNestedMean` or the exact-time engine with my two-fold labels, which they refuse. The exact-time engine's private argument has the same shape.

It is a major because section 2a.2 calls `refit()` on every engine covered, and test 2, which reads only the decorator, would pass.

**Plan change.** The decorator also copies `frozen_folds`, `frozen_seeds` and the exact-time `_frozen_folds` and `_frozen_plan`. That copy must not go into a memo that a loop holds, or every replicate's labels stay in memory. Add "edit the labels after `refit`" to test 3. With this the value stays at 1.544035.

## B5. A frozen learner stays shared

Confirmed, and an ordinary act triggers it: the user calls `fit` again on the model that was wrapped. The kept refit goes from 1.609303 to 1.537917, and inside a pipeline from 1.588751 to 1.644919. Main does the same.

The plan's reason, "it cannot be refitted", holds for the wrapper and not for the model inside it. Section 1 does not list the exception as out of scope, and section 7 does not send it to the docs.

**Plan change, preferred.** After the clone, replace each `FrozenEstimator`, at any depth of the learner, by a deep copy. Both values then stay. A fitted forest of 200 trees on 5,000 rows takes 0.12 s to copy, less than the 0.16 s of one prediction on those rows, and a refutation loop pays it once. Remove the exception from test 1 and add both cases to test 4. `docs/technical-reference/collaborative-tmle.md:432` says that `clone` returns the learner unchanged, so it needs an edit.
**Alternative.** Keep it shared, and say so in section 1 and in the user guide. That is honest and cheaper, but the silent change stays.

## B6. Polars and Arrow score columns

Confirmed: after the caller overwrites the NumPy arrays that built the frame, the study's score column sums to 5,400 and not -0.0589, on both backends. I read, and did not rerun, that `assess_score` and `targeting_curve` use this column.

It is minor. Neither library writes to its frame in place, so the caller must edit a NumPy array that they handed to polars, not to `cleverly`. The outcome and treatment read from such a frame are already safe on the prototype (1.480747 before and after). A pandas `.loc` edit does not reach the score column, on main either.

**Plan change.** `_unused_columns` returns a real copy on every backend. A pickle round trip does it for both. Add a polars frame with a score column to test 5.

## B7. Two-phase arrays

Confirmed: `phase_two`, `phase_one`, `certain` and `user_weights` are writable. Nothing is shared with the caller, main is the same, and only a deliberate write into `study.data.two_phase` changes anything.

I walked the data of all 253 sweep kinds. This record is the only one that the prototype missed. With `freeze_arrays` in its `__post_init__` no writable array is left in any kind.

**Plan change.** Add `TwoPhaseRecord` to step 5's list of records, and make test 5 walk every sweep kind.

## M1. Replacement arrays

The numbers are right. After an edit of the array given to `with_treatment`, a kept refit goes from 1.480747 to -1.480747. With the censoring mapping of `with_known_mechanisms` it goes from 0.676196 to 0.715741. I also found the longitudinal `with_treatment`: 0.675667 to 0.470917.

Steps 3 and 4 of part A already require these copies, and test 5 names `with_*`. So this is an unfinished prototype, not a flaw of the plan. Only the mapping form of `censoring_probabilities` is unnamed.

**Plan change.** Name the mapping form, `with_known_mechanisms` and `with_events`. Say in 2a.1 that the prototype did not include step 4. The improved prototype copies all of them, and each value stays.

## M2. The object graph

- Two learners with one `RandomState`: the estimate is 1.374515 in every version, and the caller's generator does not advance. The library clones each learner before each fit, so the sharing never reached a fit.
- A set that holds a learner is copied without its items. The plan's table says "item by item", so the prototype is wrong and the plan is right.
- The hazard learners keep only strings, numbers and tuples of integers, so nothing mutable passes by reference. A user's subclass could hold more.

**Plan change.** State that sharing is kept between roles and not between the parameters of two learners. Copy generators and the items of sets. Name the hazard subclass in the module's list of what stays shared.

## M3. The memo and threads

A plain thread does not see the memo. A thread started with a copied context does. A fork must too, since it copies the process; I did not run that. The sentence in the plan is therefore false.

The harm that would matter does not occur: what the thread reuses is the library's copy, never the caller's learner.

**Plan change.** Replace the sentence: "A plain thread or a spawned process starts a new memo. A copied context or a fork reuses the memo, which holds only copies." No owner check is needed.

## M4. The evidence

True: five scripts read `b1.py` or `leak.py`, which are not in the evidence; `same_numbers.py` turns a missing variance into 0 and records only the summary for the 13 curve and ranking kinds; `writable_arrays.py` skips every other kind and every failure.

I repeated the measurement without these gaps (`strict_sweep.py`): raw bytes, no default, every error named, the arrays of a result without `estimates` included. **All 253 kinds and 850 estimates equal main bit for bit, for the plan's prototype and for the improved one, with no fit error and no missing variance.** So the claim of unchanged numbers stands.

**Plan change.** Replace the two scripts by the strict one, and add the missing files or drop the scripts that need them. Test 1 states the number of kinds that it walks and fails on a kind that it cannot walk. The control of test 1 must fail on its ownership assertion and not on an error.

## The fixes together

`evidence-review/fix.patch` holds the plan's prototype with the fixes for B2 to B7, M1, M2 and extra finding 1.

- The edits of B3 to B7, M1 and the extra findings no longer move anything that I measured.
- 253 of 253 kinds are bit-identical to main. Refutation reports, with a linear pair, a forest pair and a longitudinal fit, and simulated-confounding cells are identical too.
- 1,275 tests in 19 related modules pass and 3 fail. The 3 are in the two modules that section 4, test 7 already rewrites. The full suite was not run.

## Extra findings

1. **Minor. A repeated outcome stays the caller's list.** `LongitudinalTreatment(outcome=[...])` keeps the list. After `y.pop()` the kept result's design names two outcomes of three. The estimates do not move. The adjustment set and the time-varying blocks are already tuples. Copy the design when the study is built; add it to test 6.
2. **Minor. The copy grows with a split plan.** The prototype walks the labels one by one: 1.2 ms for 1,000 rows and 95 ms for 100,000. Returning plain values at once gives 0.2 ms and 8 ms. Returning a tuple of integers whole would remove the rest.
3. **Minor. `IPSI` copies twice and gains less from a shared copy**: 0.26 ms of an 18.8 ms refit, 1.4%, inside a loop. Its `fit` calls the decorated `fit` of its base class, which starts a new memo. Letting that inner call run on the copy already made closes it.
4. **Minor. Refits inside a fit copy too.** Section 2a.2 calls bootstrap, jackknife and replicate refits "untouched". They call the decorated `refit`, so each one copies again: 2 to 10 ms in total, 1.0% to 1.2% of those fits, on the improved prototype. Correct the row of the table, or let these loops share one copy as `refute` does.

Tried and sound on the prototype:

- Frame edits with missing outcomes, weights and clusters, a longitudinal panel, an exact-time survival container and a mediation container move nothing. On main the weighted estimate goes from 1.456528 to 0.688236, and the longitudinal one from 0.675667 to 0.379513.
- A learner that writes into its input gives the same estimate, and the study's covariates stay intact.
- At 100,000 rows by 20 columns the traced peak goes from 76.3 to 77.1 MB in sample and from 80.9 to 81.7 MB with folds, with equal estimates.

Not checked: trials with external data beyond their sweep kinds, PyTorch and boosting learners, pandas 2, process pools, and the peak at the largest cell of the memory guard.

## Recommendation

**Go on with amendments. Do not stop, and do not split further than the two parts already are.**

1. Part A can start after its text names the two-phase record, the score columns and the mapping form. It has no major.
2. Part B waits for rev 4, which needs: the logged decision on the stop rule and its benchmark (B2), the copied `refit` arguments (B4), and frozen learners either copied or named as shared (B5).
3. Narrow the promise in one place: learners follow scikit-learn's constructor rule (B1).
4. No finding sets a hold.

## Is a repeat challenge due?

**No, under `guide/early-challenge.md`.** No blocker is confirmed. No fix changes the theory or a study, and none changes an estimate, standard error, interval, p-value, label or refusal of a fit whose inputs were not edited. B4 and B5 are closed by tests that fail without the fix, and B2 by corrected text and a logged decision. The amended plan still gets its ordinary reading before code, and the finished change its independent review.

One condition: if rev 4 changes the row's scope beyond this list, or drops the stop rule instead of restating it, the repeat is due and reads only that change.

## Remediation, plan rev 4

Run again on `evidence-review/fix.patch` by the row: 253 kinds equal main bit for bit with no writable array in their data; `findings.py` shows no move; `stop_rule.py` gives 0.30% to 0.38% at n = 600.

| finding | decision | section changed |
| --- | --- | --- |
| B1 | adopted: the promise is narrowed | 1, 7 |
| B2 | adopted; the reworded rule waits for the owner's decision | 2a.4, 3 (part B, steps 1 and 2), 4 (test 9), 9 |
| B3 | adopted | 3 (part B, step 1), 4 (test 4) |
| B4 | adopted | 2a.2, 3 (part B, step 1), 4 (test 3) |
| B5 | adopted, the preferred change: copy | 2a.3, 3 (part B, step 1), 4 (tests 1 and 4), 7 |
| B6 | adopted | 3 (part A, step 6), 4 (test 5) |
| B7 | adopted | 3 (part A, step 5), 4 (test 5) |
| M1 | adopted | 3 (part A, step 4), 4 (test 5) |
| M2 | adopted | 1, 3 (part B, step 1), 4 (test 4) |
| M3 | adopted: the sentence is corrected | 3 (part B), 4 (test 4) |
| M4 | adopted: the strict script replaces three, and the scripts that read missing files read their neighbours | 2a.1, 4 (test 1) |
| extra 1 | adopted | 3 (part A, step 7), 4 (test 6) |
| extra 2 | adopted | 3 (part B, step 1) |
| extra 3 | adopted | 3 (part B) |
| extra 4 | adopted: the table is corrected | 2a.2 |
