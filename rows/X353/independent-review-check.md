# X353: check of the independent review of the finished change

The [review](independent-review.md) read cleverly-tmle `20d12fd2` with its study design and the tool for the six floors. It reports 7 blockers, 5 majors and 3 minors. Its scripts ran again on that commit, and on the repair. **All but one hold.** The saved-result finding is no defect under this repository's rules. Its answers are in plan rev 12 and in cleverly-tmle ad1c3101.

## The change

| finding | check | answer |
| --- | --- | --- |
| Blocker: a shown interval cites evidence that left it out | holds. `label.py` prints `supported` three times. `G62` is not alone: the studies of `G63` (`hazard-time-varying` and its multinode form) and `G45` (`survival-node-bounds`) reject such draws too | under a row that rests on these studies alone, an estimate that reads an event-free cell is `experimental`, on the report, in the stored splits and after saving. **A rule changed: these labels.** The limits text of `G62` is corrected |
| Blocker: one cut hides unlike hazards | holds. `one.py`: a chance of .133 of an error of .01 beyond a half-width of .0019 | a drawn node, a modified policy and a trimmed plan now order the rows by their own clever weight, not only by the observation weight. The half-width becomes .018. **A rule changed: the order of these cuts.** The price is in plan 2.2: nothing for two of the three, 1.33 times at the 95% point for a drawn node with 200 rows. The claim keeps its gap where trimming or clipping lowers a weight, and the docs say so |
| Blocker: the unseen-history rule can flip at equality | holds. `decision.py` | the former sum is formed as it was, and a test reads the rule at its exact limit |
| Major: a result saved before the change cannot make a new contrast | the script is right, and it is no defect. `CLAUDE.md`, "Compatibility": no backward compatibility for saved results, no backfill, no test of an old format. `VersionMismatchWarning` is the whole contract | none |
| Minor: division by zero with a weight of 1e-180 | holds | the largest loading is taken out before the norm. Tested |
| Minor: the status table uses the raw cluster count | holds | the entry names the rounded effective count |

## The study

| finding | check | answer |
| --- | --- | --- |
| Blocker: the status gate passes without the check | holds. `status.py` | the gate reads the shift from the level's fit and applies the precedence of the statuses. A test takes the package's check out: the gate turns red |
| Major: the sizing leaves out lost fits | holds. `power.py` gives .90 for a part of the gates | the sizing draws the lost fits first, reads them at their worst in each gate, pairs each control with the rule's own hits, and tests the primary on the scale of its row, with withheld estimates as lost. A new pilot of 2,000 fits a cell gives the whole study a chance of .96, with 4,000 fits in `rare` and 6,000 in `rare_mid` (2,400 and 4,000 before). What is left of the risk is the allowance of 1% lost fits in `rare_zero` (.96): its pilot lost 11 of 2,000 where 5.9 are expected: eight samples with nobody treated and three whose only treated person dropped out |
| Major: the lower end of the paired gain is no bound | holds. `gain.py` | the page gives the observed gain and the exact conditional p-value. The decision does not change |
| Major: the hazard regression cannot hold unlike risks | holds. `law.py`: rank 3 of 4 | the five cells are declared as stress tests with a wrong outcome model, in the module, the record and the plan. The interaction is not added: the cells are there for unlike hazards under thin treatment, and the wrong model is the harder case |
| Minor: two promised readings cannot be rebuilt | holds | each row stores its status, `statuses.csv` gives the shares, and an arm `oracle` with the true hazards gives the length |

The status gate has no chance of its own in the sizing. The rule and its reading agree on every draw, or the package has a defect.

## The six floors

| finding | check | answer |
| --- | --- | --- |
| Blocker: four empty pilot keys stop a fresh run | holds. The check on the old library stopped there too | keys without a fit are left out: 72 of 76 are run |
| Blocker: an old or partial pilot can drop gates | holds. `cache.py` | the gates are built again from both sources at `run` and at `read`, and must equal the stored table. Each source must name every cell. Each pilot key must hold 400 kept or lost draws of each fit |
| Blocker: a pass from a wrong key can clear a floor | holds. `looks.py` | `read` checks the seal, the full stamp and the cells of each key, and replays its decisions from its moments with the study's `key_differences` |
| Major: the comparison can miss a deleted decision | holds. `compare.py` | it asks for the same looks, decisions, bounds and gaps for every cell that holds a key open, and for the same pilot flags on the same cells |

[`check_measure.py`](probes/floors/check_measure.py) puts these faults and others into a copy of a finished record, most of them sealed again so that the later checks must find them. So far it tried the pilots of the old library: every one of nine faults is refused, and the sound record is read. The faults in a finished key follow when the check on the old library has finished its keys (plan 5a)

## Not covered by the review

- `few-cluster-floor-tmle` has event-free cells at 4 to 11 clusters ([floor_tmle.py](probes/floors/floor_tmle.py)). Every such estimate is 0 or 1 and its interval is withheld before and after, so nothing moves.
