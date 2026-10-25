# N6 model-based-over-time: review log

## Key review (accuracy reviewer, before round 1)

APPROVED WITH CHANGES. Q7 replaced (the first was answered by one sentence). Page fixes applied on
cleverly-tmle branch `claude/project-thread-8gm0cn`:

- `title`: the blip model fits no symptom model; the sentence now names each method's models.
- `plan`: lives alone causes both symptom flags (arrow added); the discharge offer lowers day-10
  symptoms only among patients who live alone.
- `snmm-heading`: the offer-model condition added.
- `gformula-plans-reading`: the `supported` label now points to "How we know the method works".
- `compare`: the simple-model g-formula printed as a column; the check's label printed.
- `compare-reading`: check_model refits both methods on four more fold splits (10.80 against the
  single fit's 10.82).
- `assessment-reading`: unsupported "enough for the models here" dropped.
- `interpret`: "most of the gain" corrected to "more than half from the discharge offer, most of
  that among patients who live alone"; the intervals also carry the g-formula's simulation noise.
- `method-evidence`: EconML `DynamicDML` comparison is not pending; ten folds; law H.
- `sweep.py` docstring: pairwise products.

## Implementation review

Approve with fixes. Applied: the same `interpret` and `compare-reading` fixes; frame-based
witnesses in `tests/unit/test_datasets_recovery.py` (IPW with known offer probabilities against
each plan truth, symptom cell frequencies, a regression recovering the score law), each checked
with a deliberate sampler mutation; vacuous callback checks replaced with a check that the
discharge offer carries more than half of the blip model's gain; the `Returns` entry named; the
crude difference written by column name. `RECOVERY_PLANS` kept as the plans the truths report; the
notebook spells out its plans for the reader.
