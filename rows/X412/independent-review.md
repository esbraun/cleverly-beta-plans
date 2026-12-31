# X412: independent review of the finished change

**Part one (steps 1 and 2, `codex/x412` at 797dfede against plan rev 4): merge after fixes.** 0 blockers, 1 major (tests), 3 minors.
Part two (the screen and the docs) is not reviewed yet. The hold stays. The findings below go to the builder in one list with those of part two.

## Verified, no finding

- **The rule.** A separate loop version of the group, the five populations and the truths, written from the plan, agrees on 871 estimates: two and three arms, tied and continuous
  covariates, in-sample and cross-fitted fits, means, differences, ATT, ATC and ratios, a few with declared chances ([script](evidence/review-build/oracle.py), [output](evidence/review-build/oracle.txt)).
- **The refit is the user's analysis.** Each of the 18 estimates that the capability sweep accepts comes back bit for bit from a refit on its own data ([script](evidence/review-build/identity.py)). 15 or so sweep kinds could not be built
  on their own by this script, because they need the test suite's setup; CI covers them.
- **Rare arms and events.** About 230 checks on small samples with 3% to 20% treated (TMLE in-sample, by arm, cross-fitted, fold-evaluated, fold-targeted, repeated; DR-TMLE nine checks) gave only `DataError` in a failed draw, which is counted. None stopped the call ([script](evidence/review-build/fuzz.py)).
- A study fit, both reference arms, a loaded result, and `n_jobs=2` with joblib's default processes give the expected table. mypy is clean on the two new modules.
- **Departures accepted.** The configuration check before the first refit; a table for the group counts and a column that names each scenario; the seed of the fit as the default.

## Major

**1. Seven of eleven deliberate errors pass the new tests** (`tests/unit/test_interval_check.py`; the capability sweep was left out of these runs). The code is right, but nothing would show it if these parts broke:

| error put in | what it breaks |
| --- | --- |
| the group score of an ATT or ATC uses equal weights | the group for ATT and ATC |
| the rarer outcome is always taken to be the event | the divisor when events are common |
| only the upward move is scored | the group when the lower limit matters most |
| the larger set wins an equal score | the stated tie rule |
| "too low" and "too high" swapped | two reported counts. The test has one of each |
| people with different declared chances share one cell | section 2 of the plan |
| the refits keep the bootstrap | time only |

Fix: [tests.patch](evidence/review-build/tests.patch) (test file only). The code passes it and each of the seven errors fails it. [mut.py](evidence/review-build/mut.py) puts the errors in.

## Minor

2. `validation/interval_check.py`, `check_interval`: the `CostWarning` points at `_interval.py`, a file of the library, because the call comes through the mixin. It should point at the user's line.
3. `interval_check_refusal`, `other()`: the text ends in an internal name, "This is an estimate of LongitudinalResult", "of learned_rule", "of riesz_tmle". The plan asks for the kind. Use plain words, such as "several visits", "a learned rule", "a Riesz fit".
4. `_summary/vocabulary.py`, `interval_omitted`: prints "Rows left out for lowest (no change in risk)." Suggest "Left out: lowest (no change in risk)."
