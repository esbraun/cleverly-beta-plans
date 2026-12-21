Pass for the declared same-stack comparison. No finding, failed gate, red cell or need for a new declaration or study run.

# X199 independent impact review

## Integrity and recovery

The Rev 2 declaration at fa16ad6a3bec precedes and is an ancestor of 8cefd1ab26be. Only the two checkpoint files differ. Design review 2 cleared the launch and environment fixes. The interrupted replacement described in restart-review.md was an infrastructure failure. The final progress preserves all 1,794 durable results from 53c30b5ec327 and adds exactly the remaining 272 keys. No skipped or extra batch.

I parsed the committed records, rebuilt the inventory from study metadata using the declared unit constructors and recomputed the fingerprint from the script bytes, resolved library commit, ordered units and recorded environment. It matches both checkpoints and the summary (c2dfe8e429f9f888a353f145386c45bf64f66b2032c98fe7b875268ceed48361). Every batch length matches its range. Aggregating progress by unit reproduces every summary counter and the grand totals. I generated no samples and ran no fits.

| Source | Declared | Replayed by runner | Algebra only |
| --- | ---: | ---: | ---: |
| Tuning | 213,600 | 213,600 | 0 |
| Cell floor including design | 284,984 | 284,984 | 0 |
| Few folds | 425,920 | 425,920 | 0 |
| Base structural | 134,100 | 62,700 | 71,400 |
| Repeated structural | 97,500 | 59,400 | 38,100 |
| Repeated pilots | 7,400 | 4,600 | 2,800 |
| Blip projection | 9,600 | 9,600 | 0 |
| Total | 1,173,104 | 1,060,804 | 112,300 |

These are draw slots in 1,419 units. They include shared samples, unsuccessful attempts and draws outside target bands. There were 2,066 replay batches. Neither slots nor candidate checks count independent fits.

## Why the change preserves this evidence

From fbfcb13694e to 47393417cc9 the production diff is confined to support prose and structural.py. From there to 6eedadca783 the only source change is a comment above the floor. Study inputs and code, data parsing, masks, learner calls, partitions, RNG and replacement order are unchanged. The study features are finite indicators or products with the same ordering and coordinates. The old rank and exact rank agree for these small binary designs and level contrasts. At ordinary positive weights, membership and rank attribution agree with the former positive-count tests. The training wrapper, DataError and refusal_kind markers survive.

The old raw checks force the nonzero patterns and both A1 levels. The additional span checks cover additive 00, single-modifier zero and the projection patterns. In the W,A1 designs, preserving both W strata and passing the old first-node joint check forces A1 variation within each stratum. Dose nodes bypass the rule. Intercepts cannot lose a direction, including clustered and refuter cases. The runner checked 2,416,356 candidate partitions directly and certified 1,270,608 by fold capacity, including candidate replacements where needed. Stratified candidates use their actual labels. Thus each earlier failure still stops and each earlier success presents the same inputs to the learner, preserving subsequent replacement decisions.

The runner bounded 1,089,755 tables and compared 35,849 helper values directly with the base, all equal. The latter are floor-off checks. Positive dense helper designs retain the same floating calculation under the declared conditioning bounds. Active modifier and K tables cleared the count bound of 11 per arm and pattern, giving at least 5.5 information even before pooling. The 19,200 weighted node checks use the same lower bound via the weight ratio. No active sparse or exact decision was exercised by those counters. Binary intercept ties require (a−5)(b−5)=25 and thus at most 36 rows, outside these full samples. The finite population laws use ordinary positive path probabilities far above the tiny-weight branch, one fold and the floor disabled (tests/discrete_law_structural.py, structural_nested_mean_properties.py and structural_nested_mean_laws.py).

## Claim boundary

Retain the registered readings, band assignments, crediting and verdicts. No historical artifact replacement is warranted. The result is a differential for the declared study paths on the recorded stack. It provides no new coverage, calibration, comparator, overlap or general equivalence evidence. It does not establish historical byte reproduction, replay of unkeyed scratch pilot aggregates, or unchanged behavior for arbitrary user data. The synthetic controls remain important for active floor ties and training losses.
