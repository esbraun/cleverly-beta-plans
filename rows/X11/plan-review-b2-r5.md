**Verdict: amend then implement.**

# X11 (b2)(1) plan review 5 (narrow repeat)

Plan: `rows/X11/plan-b2.md` rev 5, plans commit `d9b1bdcd`. Diff read:
`git diff 1e61a47a d9b1bdcd -- rows/X11/plan-b2.md`. Scope: the memory-guard change only (1, 3.2
Memory guard, 4 W-K11, 9.1), checked on the branch `claude/project-thread-kw0z0u` working tree. The
tree was not modified.

Counts: blocker 0, major 1, minor 3, nit 2.

## Prior findings

| finding (r4) | status | note |
| --- | --- | --- |
| B1 (refusal states a factor the 2^K count breaks from K = 3) | resolved for K >= 3 | the no-factor sentence from `learned_nodes >= 3` is implementable and true for the measured cells. The reason given for keeping the factor sentence at two nodes is not true across the two-node range (new M1) |
| m1 (W-K11 bound cannot see the count) | resolved | W-K11 now pins `plans == 2**K` and `learned_nodes == K` and records the 5.84 reading; the 1.35 bound is called a lower-side check |
| m2 (`outside_range` assertion can pass for the wrong reason) | resolved | the test must find "8 regimens" and "16 regimens". Measured notes: `'2,000 units, 8 regimens, censoring'`, `'8 regimens, censoring'`, `'16 regimens, censoring'`. A `plans=1` mutation removes the phrase, so the assertion can fail |
| m3 (mislabelled evidence) | resolved | 3.2 now cites the full-prediction ratios and says what each is a ratio of. Reproduced here: K = 2, n = 20,000 reads 11.74 with the band counted and 3.31 without; the traced peak grows 14.7 to 18.1 MiB (1.23 times) from K = 3 to 4 and the prediction 164 to 267 MiB (1.62 times) |

## Claims of the new design, checked

- **Implementable.** `refusal` (`_memory_guard.py:1493`) reads only `prediction.counts`, so a
  `learned_nodes` field lets it choose the sentence, and `counts.plans` gives 2^K. The sentence it
  drops is at `:1517-1519`, as the plan says. `FitCounts` is built in `fit_counts`
  (`_memory_guard.py:1675-1780`), not at the call site, so the change also adds a `learned_nodes`
  keyword to `fit_counts` that `check_fit` forwards (`estimator.py:7328-7339`); see n2.
- **"The preview note states no factor."** True. `preview_note` (`:1540-1559`) is the prediction,
  the counts, `_whole_call`, the `LEARNERS` sentence and `_range_clause`. The K = 3 preview was
  printed and contains no factor (`review5/refuse.py`).
- **"The user can raise `max_memory_bytes`."** True. `check_fit` (`:1811-1814`) uses an explicit
  budget as given and compares it with the prediction only; `check_max_memory_bytes`
  (`utils/memory.py`) checks that it is a positive integer and caps nothing. A K = 3 fit with
  `max_memory_bytes` set to 8 times the available memory (87.1 GiB against 10.9 GiB) ran, and the
  same fit with the prediction minus one byte refused (`review5/refuse.py 3 2000`).
- **No other surface states the factor for these fits except two documents.** The result summary
  does not state the prediction; the planned-fit preview is `preview_note` (`estimator.py:7652`);
  the `max_memory_bytes` docstrings (`estimator.py:10176`) state no factor. The factor sentence
  is quoted in `longitudinal-tmle.md:3711` (listed by the plan) and in
  `scope-and-refusals.md:742` (not listed; m2).

## New findings

### Major

**M1. The reason for keeping the factor sentence at two nodes is false: an in-range two-node
learned fit already exceeds "up to 3.5 times", and the guard counts a band the learned fit never
builds.**

3.2 says "Two-node fits keep the factor sentence, since `FACTOR` was calibrated with them". The
two-node learned cell in the accuracy text (3.31, `longitudinal-tmle.md:3696-3697`) is one checked
cell. On the two-node test panel without its censoring columns (so the fit is in range, and the
refusal carries no extrapolation clause), at one worker, `review5/k2u.py` reads:

```
uncensored K=2 n=20000  V=3  band=False: peak  9.5 MiB pred  33.6 ratio 3.54  outside=None
uncensored K=2 n=50000  V=3  band=False: peak 22.1 MiB pred  83.4 ratio 3.77  outside=None
uncensored K=2 n=100000 V=3  band=False: peak 43.1 MiB pred 166.4 ratio 3.86  outside=None
uncensored K=2 n=100000 V=3  band=True : peak 43.1 MiB pred 248.8 ratio 5.78  outside=None
uncensored K=2 n=100000 V=10 band=False: peak 63.0 MiB pred 195.5 ratio 3.10  outside=None
```

So with the band off (the case the "up to 3.5 times" clause describes) three in-range cells read
3.54 to 3.86, and with the band on at a 43 MiB peak (outside the "under about 20 MiB" exception) the
reading is 5.78. The censored panel reads the same way out of range (3.59 band off and 5.38 band on
at n = 100,000, `review5/k2.py`). A static four-regimen fit on the censored panel at n = 100,000
reads 1.74 and 1.65 (`review5/s2.py`), so this is particular to the learned count, not to large n.

Part of the band-on gap has a plain cause. `longitudinal-tmle.md:2022` says "A learned regimen is
fitted alone, so no simultaneous band is formed", but `fit_counts` sets `simultaneous` from the
estimator's setting, which defaults to on, so `band_bytes` adds `2 * block * 8n` (about 82 MiB of
the 248.8 at n = 100,000). The traced peak is the same with the band on and off (43.1 and 43.1 MiB;
46.3 and 46.3 MiB on the censored panel). For the static fit the band raises the peak from 95.4 to
150.7 MiB.

**Remediation.** Apply the no-factor sentence to every learned regimen (`learned_nodes >= 2`, that
is, `learned_nodes > 0`), and say in 3.2 that the measured two-node readings (3.54 to 3.86 band off,
5.78 band on at n = 100,000) are why. W-K11's two-node contrast then becomes a non-learned fit
whose refusal keeps the factor sentence. Separately, and at the same site where `learned_nodes` is
set, count no band for a learned regimen (`simultaneous=False` in `fit_counts` when
`learned_nodes`), so the prediction and `_whole_call` stop naming a band that is not built; that
moves only the guard's band-on prediction, not any estimate or committed study artifact (the
calibration cells ran with `simultaneous=False`). If the plan prefers to leave two-node fits
untouched, it must at least replace the false reason with the measured readings and record the
two-node over-statement as a known, accepted defect.

### Minor

**m1. The W-K11 refusal-text check does not say which K it runs at, and only K = 3 tests the
threshold.** A mutation of the threshold from `>= 3` to `>= 4` passes a check run at K = 4 only.
**Remediation:** run the "just below the prediction" refusal at K = 3 and K = 4, and assert the
numbers the sentence carries ("at 3 nodes", "its 8 branch plans"; "16" at K = 4) as well as the
absence of "up to 3.5 times". With M1's remedy, add the two-node learned fit to the no-factor side
and keep one non-learned fit on the factor side, which together pin the threshold.

**m2. The documentation list misses one page and mislabels one line.**

- `docs/technical-reference/scope-and-refusals.md:742` quotes the whole refusal template,
  including "At one worker it can exceed the true peak by up to {3.5 | 3.75} times ...". It needs
  the learned-regimen variant. The plan does not list it.
- `longitudinal-tmle.md:3697` is the accuracy text's description of a two-node checked cell ("a
  learned regimen, whose four branch plans are counted against one fitted rule"), and the start of
  that sentence is pinned by `tests/diagnostics/x106_j2d_memory/generate.py:653`. Rewriting it to
  "the 2^K branch plans of a learned regimen at K nodes ... extrapolated from three nodes" would
  describe a cell that was not run. The K-node sentence belongs after the quoted refusal at
  `:3711`, and `:3516` (the meaning of R) is the right place for the 2^K count.

**Remediation:** add `scope-and-refusals.md:742` to 3.2's doc list, keep `:3697` as the two-node
cell, and put the new text at `:3516` and after `:3711`.

**m3. With the band counted, the preview and the refusal tell a learned-regimen user that the call
includes "the simultaneous band".** `_whole_call` names the band whenever `band_bytes` is nonzero.
The K = 3 preview printed here reads "counting the whole call including the prepared panel and the
simultaneous band", for a fit that builds none. 3.2 says the preview "is unchanged apart from its
`outside_range` clause", which keeps this. **Remediation:** M1's `simultaneous=False` for a learned
regimen fixes both texts; W-K11 asserts that the K = 3 refusal does not contain "simultaneous band".

### Nit

**n1. The refusal's alternative ends "or fit fewer regimens or horizons per call".** A learned
regimen is fitted alone, so it has no regimen to drop. This is shipped at two nodes too. The plan
could give the learned-regimen refusal its own last remedy (fewer nodes, or `max_memory_bytes`,
which is already first), or leave it and say so.

**n2. Anchor precision.** "Set where `check_fit` builds the counts (`estimator.py:7331`)": the
counts are built in `fit_counts` (`_memory_guard.py:1675`). The field needs a default of 0, since
`FitCounts` is constructed directly in `tests/unit/test_longitudinal_memory_guard.py` (six places)
and from recorded rows in `tests/diagnostics/x106_j2d_memory/generate.py:417`.

## Checks run

Scripts are in `/tmp/claude-0/-home-user/fa90fd02-10ae-540b-a09c-9e1520950fcf/scratchpad/review5/`,
run from the branch working tree with `PYTHONPATH=src .venv/bin/python`:

- `k2.py n V band` traces the `tracemalloc` peak of the two-node learned fit on
  `tests/unit/test_longitudinal_learned_regimen.py`'s `panel(n, seed=3)` with its `settings()`,
  at one worker, against `predict()` on the counts `check_fit` received: n = 20,000 and 100,000,
  V = 3 and 10, band on and off.
- `k2u.py n V band seed` does the same with the censoring columns not passed, so the fit is in
  range (`outside_range` is `None`); seeds 3 and 5.
- `s2.py` is the static four-regimen comparator on the censored two-node panel at n = 100,000.
- `refuse.py K n` fits the K = 3 learned regimen with `max_memory_bytes` at 8 times
  `available_memory()`, prints the preview note, and prints the refusal at the prediction minus
  one byte.
- Read on the branch: `_memory_guard.py` `FACTOR`, `LEARNERS`, `FitCounts`, `band_bytes`,
  `predict`, `outside_range`, `_whole_call`, `_range_clause`, `_factor`, `refusal`,
  `preview_note`, `fit_counts`, `check_fit`; `estimator.py:7250-7340` and `:7652`;
  `utils/memory.py` `check_max_memory_bytes`; `longitudinal-tmle.md:2022, 3516, 3690-3715`;
  `scope-and-refusals.md:742`; the refusal-text test at `test_longitudinal_memory_guard.py:1698`
  and the doc fragments of `generate.py:640-670`.
- Review 4's K = 3 and 4 readings were not rerun; the K = 2 censored n = 20,000 reading (11.74,
  3.31 without the band) reproduced exactly.

## Remediation (plan rev 6)

| finding | adopted | section changed | note |
| --- | --- | --- | --- |
| M1 | yes (the full fix) | 3.2, 4 (W-K2, W-K11) | the no-factor sentence applies to every learned regimen, two nodes included, with review 5's two-node readings as the reason; `fit_counts` counts no band for a learned regimen. W-K2 now pins the two-node counts apart from the band term |
| m1 | yes | 4 (W-K11) | the refusal-text check runs at K = 2, 3 and 4 and asserts K and 2^K in the sentence; a static fit keeps the factor sentence |
| m2 | yes | 3.2, 7 | `scope-and-refusals.md:742` added; the K-node text goes at `:3516` and after `:3711`; `:3697` left alone |
| m3 | yes | 3.2, 4 (W-K11) | resolved by counting no band; W-K11 asserts no band in the text and that forcing the band on changes the counts |
| n1 | yes | 3.2, 4 (W-K11) | the alternative drops "or fit fewer regimens" for a learned regimen |
| n2 | yes | 3.2 | `learned_nodes: int = 0`, set in `fit_counts` |
