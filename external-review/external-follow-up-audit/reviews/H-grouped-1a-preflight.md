# Grouped H 1a preflight

**HOLD for remediation.** Static review of plans 083e418c51ffd1b03b7a017cef536a3e786c780a and library e42b72ba6b8aea7dde178f4c02ab8eb85654a62e. No execution, cloud inspection, reservation or empirical acceptance.

## Release blockers

1. [Raw dispatch](../probes/H2/grouped_cell.py) can continue after an unexpected construction success. In work, a raw constructor returning normally immediately invokes the plan or estimate. In run, any CleverlyError classified as refused on the preview path, including a late refusal with no learner or a different DataError, permits the independent estimate process. The [reader](../probes/H2/grouped_read.py) detects the violation only after both processes. Stop immediately upon raw construction success, preserving evidence without invoking the next method. Require the full construction path, DataError, x99, 500 levels, remedy and zero calls before progressing from either raw path. Keep independent receipt checks. Test wrong-reason and late preview refusals with an assertion that no estimate is dispatched.
2. The [design recheck](H-supplement-design.md) requires passing planted failures before release. Prepare only tests a duplicate manifest. Other checks require newly measured records in verify and read. Provide pre-release positive and negative record fixtures with no study or learner execution, exercise the same validation functions, and retain the live checks. A preview fit inserted by verify currently leaves the learner union, overhead and largest matrix stale and uses width 148 even for raw q=100. Timing rejects it even with the preview guard removed. Make the mutation internally consistent and require the intended rejection reason. The stale warm plant calls require on its own comparison, bypassing the production receipt check. Route both comparisons through one validator. Include a wrong raw cardinality with remedy intact, plus a missing remedy with name and cardinality intact.
3. [Manifest](../probes/H2/grouped_read.py) compares strings against H2 tuple keys and globs only one level under runs. An earlier attempt under runs/H-grouped-1a/OTHER-WORKER/KEY.jsonl is invisible. The same worker directory is protected by mkdir. Check historical nested attempts including started or uncertain keys while excluding current output during verification, and compare canonical key names. Plant a prior nested start. Keep the required independent private-prefix reconciliation.

## What checks out

The [shell dispatch](../briefs/short.sh) selects the locked study environment. The [arm](../briefs/H-grouped-1a.sh) restricts suffix, SHA and 6600 argument, checks pins, archives gate before start and verifies each bundle before the next key. The six identities and order match GL, GS within raw L0 1k, grouped L0 10k, grouped L1 10k, all p=100. Hardware checks require Linux GCE, eight CPUs and affinity, quota coverage and 30–33 GiB. Both cell gates require 4 GiB available. Sampling retains the 3 GiB floor and strict RSS cap. The 3300 s monitor spans both children and the shell checks 3500 s after gate transfer. Live lifetime, transfer costs, quota evidence, archive integrity and clean shutdown remain operational checks.

H1 preserves the numeric draw, original index, seed 402, two folds, one job, weights and model definitions. Only x99 changes. The pinned study constructor calls design.prepare. Longitudinal data sorts observed levels, refuses above 50 and drops c000 here. Grouping produces 99 numeric columns and 49 indicators. Baseline-first history supports the five-column L0 interpretation. L1 consumes full width. The reader compares per-column digests including reference rows and independently shuffles seeded labels. The single split uses seed 402 directly. The public study narrows the mapping to the contrast. GS requires horizon 2. The grouped estimate clock covers construction through return, followed by separate audit. Three warm observations follow the cold call. Check warnings, CPU and abnormal design rises manually as briefed.

## Conditional pricing

The four [numeric H1 pilot records](../runs/H-ladder-pilot/) have status sidecars 0, matching pin, Debian 12, Python 3.13.18, eight-way affinity, matching package versions and thread settings, zero preview calls, four completed estimates each, GL 12 fits within 8–12, GS 10 within 6–10. The [brief](../briefs/H-grouped-1a.md) matches the four walls per row and the following values in its order.

| Route | Plan s | Elapsed s | U including plan s | Peak bytes |
| --- | ---: | ---: | ---: | ---: |
| GL L0 | .110 | 12.600 | 10.78 | 332693504 |
| GS L0 | .103 | 12.436 | 10.71 | 332394496 |
| GL L1 | .111 | 123.236 | 11.87 | 525254656 |
| GS L1 | .104 | 102.644 | 12.14 | 529862656 |

The 120 and 450 s allowances cover the proposed width and audit factors. Both 90 s raw allowances include two startups. Six launches total 1320 s. With 22 normal archives and stated overhead the two tests use 2800 against 3600 and 6270 against 7200. Two hours is plausible conditional on the assumptions. Reprice after changes. A pilot grants no slope, joint-size or encoding-only conclusion. Keep §7 open and protect existing commitments. Require a fresh review, ledger and attempt reconciliation, clean pushed revision and explicit coordinator release.
