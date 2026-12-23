# X237 Part B plan review 6

**Verdict: amend then implement.** Followed to the letter, section 3 gives wrong `supported` labels: a band over targets that no study measured, and a replay past the studied truncation bound. The cause is one definition, `before_width`. The fix is text in section 3 and tests in section 5. The rule, `E`, the limits, the pairs and the study stand.

Read: [plan-b.md](plan-b.md) rev 6 at plans main `c74b7b84`; code at cleverly-tmle `40bdbdc3`.
**Counts:** 1 blocker, 1 major, 2 minors, 1 nit.
Script and output: [stages.py](pilot/longitudinal/review6/stages.py), [stages.txt](pilot/longitudinal/review6/stages.txt), run from cleverly-tmle with `OMP_NUM_THREADS=1 .venv/bin/python <path>/stages.py`. The new fields do not exist yet, so the script calls today's functions on the records that the plan's text would hand them.

## Findings of review 5

| finding | resolved? | note |
| --- | --- | --- |
| 1 width of a derived quantity | Partly | The record now holds the ratios, pairs name `Kind`, and the tables and the stop rule count restricted means. But `before_width` as defined loses later conditions (finding 1), and the kind and interval do not reach a bootstrap combination (finding 2) |
| 2 projected level | Yes | Sections 2 and 4 agree |
| 3 point pairs | Yes | `None` answers every kind, and a test covers both sorts of pair |
| 4 size of a pair | Yes | |
| 5 "The last two" | Yes | |

The remediation table is true for findings 2 to 5. For finding 1, "each kind derives its own label from the record alone" does not hold yet: a percentile combination and a withheld one cannot tell which kind they are.

## Findings

### 1. Blocker. `before_width` is a snapshot, so every condition added after it is lost when a combination or a replay restarts from it

The plan says four things that do not fit together:

- `before_width` is "the record from before the width check" (line 232). The width check runs **before** the target check (line 237).
- Each constructor that rebuilds a record "carries both" fields (line 232). So `qualify_target` (`_support.py:5249`) and `replay_support` (`:5415`, `:5436`) copy `before_width` unchanged.
- A combination and a band combine the records "from **before** the width check" (line 233).
- A replay applies `qualify_width`, which "starts from `before_width`" (lines 236, 243).

So the unmeasured-target sentence and the truncation sentence are written on the record and then skipped. The width sentence hides this only when a ratio stays past its limit. In the usual case of a narrow fit, a pair-answered ratio or a withheld interval, the label turns `supported`. From `stages.txt`:

| case | today | from `before_width` |
| --- | --- | --- |
| `G01`, default band over three targets that its studies did not measure | experimental | **supported** |
| `G01` and `G11.nodes4`, derived estimate of unmeasured inputs, before any check of its own target | experimental | **supported** |
| `G01` and `G11.nodes4`, replay with a truncation reason | experimental | **supported** |

- **Bands.** `band_support` (`:5643`) lifts the target check only when the members are exactly one of `row.measured_bands`. `G01` declares none. The new step lifts it for every band.
- **Contrasts.** `result.contrast` checks its own target afterwards (`longitudinal/estimator.py:2866`), so its label survives and the reasons of its inputs do not. The `support` column of the total-risk frame (`:3760`) combines with no later check, so its label is wrong.
- **Other later steps.** The same loss hits the refit-count sentence (`_finalize_bootstrap`, `inference/results.py:1816`, and the prefix at `:1929`), the sparse-history note of a replay (`_noted`, `_arm_leverage.py:1034`), and the restricted-mean check (`longitudinal/estimator.py:3375`) when an E-value or another combination reads the result.
- **No test catches it.** Section 5 replays at the fitted bound, or from withheld to shown. "Order" uses only measured targets.

**Remediation.**

1. Define `before_width` as the record **without the width sentence and with every other condition**. Each step after `qualify_width` applies to the record, to its `before_width` and to its `row_record`, as `replay_support` and `_noted` already do for `row_record`.
   Name the steps: `qualify_target`, `replay_support`, `_noted`, `_finalize_bootstrap`, the count prefix of `derived_bootstrap`, `_qualify_restricted`.
   Two of them return early for a record that is not supported (`qualify_target` at `:5242`, `_qualify_restricted` at `:3320`). They must still treat the `before_width` of a record that only the width made experimental.
2. `before_target_check` must undo the target check inside `before_width` too. Otherwise a restricted mean, a ratio or a measured band of width-experimental members inherits the check that `own_target` leaves out.
3. A replay calls `replay_support` on `before_width` first, and then `qualify_width`.
4. Tests, each on a narrow fit, on a fit answered by a pair and on a wide one: a band with one unmeasured member; the total-risk frame over unmeasured levels; a replay at a bound outside the studied ones; a percentile summary with a failed refit, then a ratio of it; a restricted mean of wide, unmeasured levels with a pair of its own kind, which stays supported. Mutation: `before_width` copied unchanged must fail.

### 2. Major. A percentile restricted mean is combined as `derived`, so its pair can never answer

`derived_bootstrap` calls `combine_support(parents, kind="derived")` for every quantity (`inference/results.py:1920`). It takes no kind, and `with_derived_bootstrap` (`:1959`) and `_linear` (`longitudinal/estimator.py:3470`) pass none. `_qualify_restricted` runs afterwards and returns a record that is not supported as it is (`:3342`).
With `qualify_width` inside `combine_support`, the percentile record of `rmst('always', 5)` is therefore judged as `derived`. The new row of section 4 for `boot_rmst_survival` calls for a pair of kind `restricted_mean`, percentile. That pair is not consulted, and the cell is past its limit in every draw (`review5/rmst.txt`), so the label is lost for good.
An implementer who registers the pair as `derived` instead licenses every percentile ratio and contrast of the row.

`combine_support` also has no interval, although a pair needs one, and the `options` of `qualify_width` is not defined. The text needs the kind too: for `derived` it says that the interval can be too narrow, which is false of a refit interval.

**Remediation.** Name the interval as an argument of `combine_support` and `qualify_width`, in place of `options` or beside a definition of it. Pass the quantity's kind and `"percentile"` through `with_derived_bootstrap` and `derived_bootstrap`. Say whether the row check there keeps `derived` or moves to the new kind: `G11.nodes4` licenses both, so either keeps today's label. Test: `boot_rmst_survival`'s own design with its pair reads supported, its percentile ratio does not, and the sentence is the refit one.

### 3. Minor. A combination of withheld levels cannot know that it is withheld

Section 5 asks that "a contrast and a band of two withheld levels of one row stay supported", and section 1 leaves the point estimate's own support alone. A withheld level stores `wide` with no sentence. A level whose ratio a pair answered looks the same: supported, `wide` filled, no sentence. `combine_support` gets the kind `derived` and no status, so it writes the width sentence on an estimate that shows no interval. Today two such records combine to `supported` (`stages.txt`, last line).
**Fix:** the caller passes the interval `"point"` when the status of the new estimate withholds it (`smooth_contrast`, `ratio_contrast` and `band_support` all hold the status), and `qualify_width` then writes nothing. This uses the argument of finding 2. Keep `wide`, for a later replay.

### 4. Minor. Two paths drop the width sentence

- **An already experimental record.** Rev 5 said that `qualify_width` "appends the sentence". Rev 6 says only that "a supported record becomes experimental with the sentence" (line 236). Part A writes it beside the other reasons (`support_for`, `design_width_reason` appended to `reasons`). A fit with a truncation condition and a wide model would hide the second.
- **A combination without a kind.** `_narrow_bands` and `_narrow_bootstrap_band` (`study.py:4432`, `:4486`) call `combine_support([bands.support, _NARROWED_BAND])` with no kind. The members are read from before the width check and no `qualify_width` follows, so a narrowed band loses the sentence. Its label stays experimental.

**Fix:** say that an experimental record gains the sentence too. Pass the band's kind to the width step in these two calls. Test both.

### 5. Nit. "and N other regressions" can count one regression several times

A `DesignWidth` now holds the horizon of the estimate that reads it. The union of a restricted mean over horizons 1 to 4 of a hazard fit then holds the same visit-1 hazard four times, and rows and events of one regression are two entries.
**Fix:** match pairs on every entry, and count the distinct regressions (plan, cause, visit, role, and horizon only where the fit has one).

## Checks with no finding

- **A level at the time of the fit.** `of`, then `qualify_width`, then the target check gives the right label, and `row_record` holds the ratios.
- **Point fits.** Both new fields stay empty and outside equality, a point pair of `None` answers every kind, and `combine_support` then runs as today. Nothing changes but the events, if Eric agrees.
- **Save and load.** The record holds only frozen dataclasses, so the fields travel with it.
- **Pairs at a member's horizon.** The rule, its table rows and its tests agree, and the numbers match `review5/rmst.txt`.
- **Unread width.** Its entry has no role or visit, so no longitudinal pair matches it.
- **Form.** Every table has one number of columns throughout. No leftover of rev 5 was found beyond the points above.

## Remediation, rev 7 (2026-12-23)

| finding | verdict | section |
| --- | --- | --- |
| 1 | adopted, by turning the order round | Section 3, "The width rule". The width is a layer over a record: `Support.base` is the record with every other condition, each step works on the base, and the width is written last. So no step can restart from an older record. `row_record` and `before_target_check` keep their meaning. Tests and mutations in section 5 |
| 2 | adopted | Section 3: `interval` replaces `options`; the percentile path passes the quantity's own kind; `DesignWidth.refits` selects the refit wording; a test |
| 3 | adopted | Section 3: the interval `"point"` when the status withholds |
| 4 | adopted | Section 3: the sentence joins an experimental record's reasons, and the narrowed bands follow the rule |
| 5 | adopted | Section 3: distinct regressions |
