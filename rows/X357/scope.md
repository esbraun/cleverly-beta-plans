# X357 Count a policy's followers by the part of the estimate they carry

Opened on 2026-12-28 by [X353](https://github.com/esbraun/cleverly-beta-plans/blob/535cbc30af97c2fabe345033048e6db906466414/rows/X353/plan.md). Seen on cleverly-tmle `e5b8b2c1`. Not triaged.

## Finding

A longitudinal estimate reads `experimental` when fewer than 20 rows follow its regimen (`sparse_history_labels`, `src/cleverly/longitudinal/estimator.py:5418`). The count is one Kish count over all followers at the last node. For a policy or a rule it can be in the hundreds while a part of the estimate rests on four rows: a treatment level that few took, or a stratum in which few did what the rule asks. The label then stays `supported`.

## Evidence

[X353's probes](https://github.com/esbraun/cleverly-beta-plans/blob/535cbc30af97c2fabe345033048e6db906466414/rows/X353/probes/results.md), 2,000 rows, a policy that gives 20% to a level that .3% took: estimates labelled `supported` in which every cell has an event cover .874 (672 estimates) and .906 (425). The median count is over 90. A rule that treats a stratum in which 1% are treated covers .619 for its contrast (480 estimates, on a configuration that no row supports).

## What to settle

1. A count by treatment level or by part of the plug-in, and its floor. A part that holds 1% of the estimate should not cost the label.
2. Whether the iterated mean, `SDR` and `IPSI` show the same.
3. Which registered rows would lose the label.

[X334](../X334/plan.md) leaves sparse arms out. [X355](https://github.com/esbraun/cleverly-beta-plans/blob/a5053a9bb8f22cd39f1a378d07d744b75e363d2b/rows/X355/scope.md) covers histories that nobody took.
