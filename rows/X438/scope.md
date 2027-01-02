# X438: a restricted mean survival difference is withheld while the same difference in time lost is shown

Found on 2027-01-02 by the readings of cleverly-tmle PR 1392 ([X385](https://github.com/esbraun/cleverly-beta-plans/blob/8b4b913bf86e798d9122b8eaa03c108be2819f0e/rows/X385/scope.md)).

**What happens.** When one plan's followers in a group all share one outcome, X385's check shows the difference of two risks only if it can pair them and allow for the hidden variance. A difference in restricted mean time lost is such a pair and gets its interval. The difference in restricted mean survival time, which is the same number with the opposite sign, is withheld, at every time spacing. To a user these are one fact with two signs.

**Cause.** The match looks for the slopes (1, -1), or (d, -d) for a time spacing d, and not for (-d, d). A committed test asks for the present behavior: `gain(-weight)` in `tests/unit/test_level_bound.py`.

**Severity.** S3: an interval is withheld without need. No wrong interval is shown.

**The work.** Match the pair in the order of its sign, in the one function that restores a stored pair. Turn that test line into an equality: the reversed interval, with its ends swapped. Check both orders at several spacings, the adaptive IPTW contrast with reversed weights, bands, the bootstrap, and a saved and loaded result. Everything else stays bit for bit.

**Also here**, found by the last reading of PR 1392. None shows a wrong interval.

- `contrast` with slopes other than (1, -1), such as (2, -2) on a hazard pair, gives the symmetric interval where `linear_functional` gives the skewed one. The SE is the same and the lower limits are 3% apart. Older than X385. Settle which one holds and give both calls the same.
- `contrast` with such slopes withholds a restored pair.
- A stored pair with a valid interval but no record of a constant level still blocks a restored one.
- Stored pairs that disagree can withhold one order and show the other.
