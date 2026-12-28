# X54, part S-l3: check of the independent review of the rerun

Reviewed change: cleverly-tmle `7780ae27...3bfad3c2`. Report: [independent-review-l3-rerun.md](independent-review-l3-rerun.md). A session that did not write the change checked its four findings.

**The merge waits for a second rerun.** The new floor table agrees with the record, but three floors that were not rerun fail the study's rule on the changed code. A sentence on the page is not enough. The second rerun can be about half the size of [its brief](rerun2-l3-brief.md).

| # | finding | their rating | verdict | severity here | new or older | must close before the merge |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | the probe can leave a floor too low | major | confirmed; [the implementation review](implementation-review-l3-rerun.md) has since found three such floors | **blocker** for the page's claim; small effect on a user | the claim is new; the three floors of 20 are on main | yes: second rerun, then the text |
| 2 | the record test accepts missing or stale lost fits | major | confirmed as a gap; the committed losses are right | minor | the sampled replay is older; its use on a merged record is new | yes, it is cheap and the next merge uses it |
| 3 | a wrong configuration name of the right length passes | minor | confirmed; it moves no number | minor | new | with the second rerun's list |
| 4 | the validation grid states the old degrees of freedom | minor | confirmed | minor, text | new | yes |

## 1. The probe can leave a floor too low

**The mechanism is real.** The second control clause gives every lost fit the largest standard error (SE) of the fits that ran. X319 makes a few SEs very large. One of them can fail a count that loses fits, with no newly hidden interval. The probe looked for hidden intervals and for the median SE, so it cannot see this.

**How exposed the retained cells are** (`margin.py`, from the committed moments). For each retained passing cell with a lost fit, I raised one shown SE until the clause failed.

| one SE, as a multiple of the cell's mean | retained cells with a lost fit that would fail, of 2,608 |
| ---: | ---: |
| 10 | 0 |
| 20 | 73, of which 71 at their floor |
| 30 | 962 |
| 50 | 2,139 |

The first rerun shows multiples of 23 to 32 on the four cells that failed this way. The lowest tolerances, 16 to 18, are on `k2_l3_none_survival` at 20 clusters, where the implementation review then found its failures.

**How often the probe was wrong where the first rerun can tell** (`screen.py`). The first rerun read 97 counts that the probe had cleared. Two failed, both on this clause and both at 13 clusters of `k2_l2_censored_survival`. None failed on coverage.

**The failure rests on single draws.** I fitted the identity link of `k2_l3_none_survival`, `unequal40`, 20 clusters, cross-fitted, estimated mechanism, on 8,000 fresh draws (`fresh.py`, `read_fresh.py`). 78 fits were lost.

| coefficient | bound, study's draws (implementation review) | bound, fresh draws | largest SE over the mean, fresh | coverage, fresh |
| --- | ---: | ---: | ---: | ---: |
| `t` | 1.262 | 1.185 | 10.0 | 0.937 |
| `1` | 1.204 | 1.091 | 5.6 | 0.946 |
| `W1_s` | | 1.171 | 10.2 | 0.946 |

The limit is 1.20, so this configuration passes on fresh draws. Coverage over all draws, lost fits counted as misses, is 0.937 to 0.947 on its six coefficients. So a user with 20 clusters meets an interval that covers, and that is far too wide in a rare sample. **This does not excuse the red cells.** The study declared its draws and its rule before the run, and on them the floor fails. A pass on other draws must not replace that.

**Why a sentence is not enough.** The page says that every other cell stands and that no verdict is in doubt. That is false for three keys, and a study reruns when there is strong reason to believe a passing result is false.

### Does the brief cover it, and could fewer cells settle it?

It covers it. Its 2,896 configurations are exactly the retained ones at or above a floor below 40 (`split.py`).

**654 configurations (4,175 cells) settle it, at about 53% of the brief's CPU.** They are listed in `evidence-l3-rerun-review/needed-configurations.csv.gz`:

- all 458 that lose a fit;
- every count at its floor;
- every one with a cell that has less than 0.02 of coverage to spare at the last look.

The other 2,242 lose no fit, lie above their floor and have at least 0.02 to spare:

- **Clause 2.** With no lost fit, one SE of 31.7 times the mean gives a bound of at most 1.109 at 8,000 draws. In the first rerun no control clause failed on a cell without a lost fit, among 7,757.
- **Coverage.** Every coverage failure of the first rerun had at least 3.1% of its draws withheld. The probe found no hidden interval in the 57,600 retained rows it refitted. It did not refit every one of these configurations.

This is an inference from committed data, not a refit. If the second rerun raises a floor onto one of the 2,242, that count is read too. The full brief is also sound, and leaves no floor on the old code. It costs about twice as much.

**Not adopted.** The report estimates an average floor of 13.2 from 100 shifted starts. They share two draws, so the number describes one key and is no error rate. The 2 of 97 above is the better one.

## 2. The record test accepts wrong losses

**Confirmed.** With the first run's loss file, 156 cells miss draws, and the sampled replay sees none. With no rerun losses, 1,121 do. On the committed file every cell adds up, on the count and on both sums of the draw ids (`losses.py`). The step that merges a rerun replays each of its keys before it writes, so a fault there would need a new error in the merge itself. That makes it minor.

**Fix tried** (`losses.patch`): `record_differences` checks the three sums over the whole record, in 0.2 s, and the constructed rerun loses a fit that the first run did not. The new test puts the first run's losses into the rerun's record. The 12 rerun tests pass. On the committed records of S-l2 and S-l3 the check finds nothing, and with the first run's losses it names the 156 cells. The patch changes no number.

## 3. A wrong configuration name passes

**Confirmed by reading the check.** The list is provenance: no verdict or floor reads it. Pin a digest of the sorted list next to the rerun's commit, once the second rerun has fixed the list. The implementation review found the same (its finding 5).

## 4. Degrees of freedom in the validation grid

**Confirmed.** On the primary configuration at 10 equal clusters, 38 of the 100 audit draws read fewer than 8 degrees of freedom, and the lowest is 5.57. Suggested words: "on t with two fewer degrees of freedom than effective clusters, or fewer where fewer clusters decide the coefficient".

## What the report missed

- The three failing floors themselves. It named the uncensored survival design with two levels. The failure is on the one with three.
- In-sample `msm_log` on `k3_l2_none_end` has the least coverage to spare of the configurations without a lost fit: 0.0023 at 18 clusters and 0.0025 at 19. The probe did not read 19 or 20. The 654 include them.

## Recommendation

Run the second rerun on the 654 configurations, register it, reword the page and the recorded-before row from it, and take fixes 2 to 4 in the same change. **A repeat of the independent review is due** ([early challenge](../../guide/early-challenge.md)): the second rerun can move floors, which are labels. It reads only the second rerun's registration and these fixes, and it clears the hold.
