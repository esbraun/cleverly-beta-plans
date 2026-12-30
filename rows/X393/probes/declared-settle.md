# Declared before the draws: refits that solve their targeting in full

The rule under test (rule 4): every refit of a jackknife or refitted replicate variance runs with the
default targeting controls, whatever the full fit declared. A design that centres at the full
estimate centres at one more such refit when the fit's controls differ. A refit whose equation has a
finite solution and is still open counts as failed. Trial: [settle.patch](settle.patch) on
cleverly-tmle `2e70534f`. Only the exact witness of `truth.py` and `declared.py` had been run with it.

| test | script | input | limit |
| --- | --- | --- | --- |
| D1 default fits | [screen.py](screen.py) | 18 configurations (routes J, R and L, both designs of `LTMLE`, hazards, survival, working models, three arms, bounded outcomes, one-step), three event rates (common, about 6%, about 1.5%), seeds 41000 to 41011 | every estimate, status, SE and interval equal to main in every bit. No interval lost |
| D2 controls do not matter | [controls.py](controls.py) | six limited controls on four configurations, seeds 42000 to 42007 | the SE of every estimate within 1e-6 (relative) of the default fit's SE wherever both show one. An interval missing beside a default interval is a failure |
| D3 sampling | [sampling.py](sampling.py) | JK1, 20 groups of 15, `step_bound=.05`, `max_iter=200`, rules `sample_size` and `scaled_var`, and default controls, 600 samples from seed 43000 | rule 4: mean SE over the spread of the estimate between .90 and 1.15, and coverage no more than .015 below the default fit's on the same samples. For main no limit, reported |
| D4 X369's losses | X369's `rev3/mixed.py` design, [mixed369.py](mixed369.py) | seeds 375 to 454 as there | every fixed-arm interval that main shows, and whose fit alone gives the same SE, stays |
| D5 open by the interval | [pinned.py](pinned.py) | `submodel_alpha=.99` with rare events, seeds 44000 to 44029 | no limit. Count intervals that rule 4 takes, and how the full fits stood |

**Stop.** If D1, D2 or D4 fails for a reason that is not an error in the trial patch, the rule is dropped. If D3 fails, the
rule is dropped or the row ends in "document the limit". A changed patch is named, with the run it replaced.
