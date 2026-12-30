# X385 working model probes

**Historical rev 4 counts.** “Caught” uses exact ratios. This table does not test invariance to recoding. With V centred at .3 or multiplied by .1 the exact partition missed 21/21 flat differences in each case. With mean centring or standardisation it missed 18/21 each. [Rev 5](../rev5/results.md) replaces that calculation and keeps the 32 shown `small` intervals (31 hits). The numbers below remain the rev 4 record.

Each row has 60 fits on the [frozen list](models-declared.md). All completed. The target is the declared coefficient. A catch is a flag on a nonempty flat level in a declared group it reads. A wrong flag is one outside that set. Hits count the shipped interval containing the target. A flag can meet an existing refusal. The last two columns describe that price.

| case | flat | caught by original blocks | caught | missed | wrong | hits / shown today | hits / shown among flags | empty site |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| three | 32 | 32 | 32 | 0 | 0 | 28/60 | 0/32 | 0 |
| units | 32 | 32 | 32 | 0 | 0 | 28/60 | 0/32 | 0 |
| masses | 32 | 32 | 32 | 0 | 0 | 28/60 | 0/32 | 0 |
| ghosts | 34 | 34 | 34 | 0 | 0 | 26/60 | 0/34 | 0 |
| regimens | 32 | 32 | 32 | 0 | 0 | 28/60 | 0/32 | 0 |
| visits | 32 | 32 | 32 | 0 | 0 | 28/60 | 0/32 | 0 |
| crossed | 32 | 32 | 32 | 0 | 0 | 28/60 | 0/32 | 0 |
| loglines | 32 | 32 | 32 | 0 | 0 | 27/60 | 0/32 | 0 |
| sdr | 32 | 32 | 32 | 0 | 0 | 28/60 | 0/32 | 0 |
| tilt | 20 | 20 | 20 | 0 | 0 | 40/60 | 0/20 | 0 |
| small | 32 | 0 | 32 | 0 | 0 | 59/60 | 31/32 | 0 |
| site1 | 33 | 33 | 33 | 0 | 0 | 0/0 | 0/0 | 27 |
| site4 | 35 | 35 | 35 | 0 | 0 | 15/15 | 5/5 | 3 |
| survival-iterated | 40 | 40 | 40 | 0 | 0 | 55/60 | 38/40 | 0 |
| survival-hazard | 40 | 40 | 40 | 0 | 0 | 55/60 | 37/40 | 0 |
| survival-hazard-lines | 40 | 40 | 40 | 0 | 0 | 55/60 | 37/40 | 0 |
| competing-iterated | 43 | 43 | 43 | 0 | 0 | 55/60 | 40/43 | 0 |
| competing-hazard | 43 | 43 | 43 | 0 | 0 | 54/60 | 39/43 | 0 |
| competing-hazard-lines | 43 | 43 | 43 | 0 | 0 | 54/60 | 39/43 | 0 |
| line | 0 | 0 | 0 | 0 | 0 | 57/60 | 0/0 | 0 |
| quadratic | 0 | 0 | 0 | 0 | 0 | 57/60 | 0/0 | 0 |
| additive | 0 | 0 | 0 | 0 | 0 | 57/60 | 0/0 | 0 |
| logline | 0 | 0 | 0 | 0 | 0 | 57/60 | 0/0 | 0 |
| sdrline | 0 | 0 | 0 | 0 | 0 | 57/60 | 0/0 | 0 |
| ipsiline | 0 | 0 | 0 | 0 | 0 | 58/60 | 0/0 | 0 |
| weighted | 0 | 0 | 0 | 0 | 0 | 57/60 | 0/0 | 0 |

The first block calculation uses the closing check's cutoffs. It misses small. The first exact pass also tested each read block in full. The final pass restricts it to nonzero loadings. The two exact passes agree on every declared draw and no unrelated base was flagged. The additional attack below distinguishes them. The seven smooth controls retain all 420 intervals, with 400 hits.

A one-person site has no interval to judge. A four-person site loses five shown intervals, all hits. The other refusals are already present. Status counts on these two sites follow.

- site1 has 60 few_deciding_units_plugin.

- site4 has 45 few_deciding_units_plugin, 15 sparse_arm_plugin.

The [added attack](attack_models.py) puts a rule at the centre of two static plans with opposite predictors. Static outcomes vary. Treated followers of the rule all cost zero. The difference of static means is −2.5. For predictors ±x independent of that outcome, the slope is −2.5 E[x] / (2 E[x²]), hence −1.25 for x = 1 and −1.25 × 12/13 for x uniform from .5 to 1.5. The middle plan has zero loading for this slope. Checking it anyway loses 60/60 intervals in each version, 56 covering in each. The [rev 4 masks](support.py) keep all 120 and flag all 120 intercepts. [Output](attack-models.out) also checks the partition by enumerating all splits of 100 small designs, the coefficient reads by ranks, link changes and a one-bit weight change.

For the [original table](repeat.out), read columns by their headings. The first test of tiny is itself the intercept. Its base flag is the target flag. The two additive stress variables share the Z slope and remain outside the guarantee. The additive smooth control above uses ordinary gamma costs and checks Z. These probes measure a decision on fitted samples. They do not certify coverage.

Reproduce from the workspace root with the library source and root on the import path, bytecode off and one numerical thread. Run repeat.py, fresh.py, attack_models.py and summarize.py in a copy to reproduce the historical table without this correction. The archived draws.csv is the first pass, before deleting the unrestricted block test. To repeat that pass insert `yield group == b` immediately before the last yield in support.py and direct fresh.py to a new file. The final fresh.py resumes verified.csv by case and index. For iterated events its pseudo-outcome learner is linear because the classifier alone is refused at longitudinal/estimator.py:8765-8779. Both passes use those same settings.

Recorded fitting and mask CPU seconds, first and final pass, excluding imports, are 348.27 346.92
