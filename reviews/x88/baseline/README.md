# X88 (0b): baseline reader reviews of the example notebooks

Item (0b) of [X88-plan.md](../../../X88-plan.md) (section 3.6). Run 2026-10-23 on cleverly-tmle
main b20827c6, with the guide and renderer that (0a) merged in #452. Each file below holds the
mechanical report and one isolated Opus 5.5 medium persona review (data-scientist card), verbatim.
It is the owning thread's starting list, not a pass or fail: every page predates the rewrite.

## Coverage

The plan runs the baseline on notebooks with no open X86 branch. On b20827c6 that is eight of the
ten, because X86 (a) (#444), (c), and (i2) (#449) have merged since the plan was written:

| notebook | baseline here | blocking / tell / minor flags | main-path words (budget) |
| --- | --- | --- | --- |
| point-treatment-tmle | [yes](point-treatment-tmle.md) | 15 / 13 / 14 | 5,274 (2,000) |
| cross-fitting | [yes](cross-fitting.md) | 20 / 14 / 14 | 5,481 (2,000) |
| collaborative-tmle | [yes](collaborative-tmle.md) | 17 / 14 / 15 | 5,767 (2,000) |
| interventions | [yes](interventions.md) | 17 / 13 / 12 | 6,855 (2,600) |
| msm-projections | [yes](msm-projections.md) | 16 / 14 / 12 | 6,630 (2,000) |
| longitudinal-survival | [yes](longitudinal-survival.md) | 17 / 14 / 12 | 5,045 (2,000) |
| sequential-offers | [yes](sequential-offers.md) | 15 / 14 / 14 | 6,289 (2,600) |
| sequential-pricing | [yes](sequential-pricing.md) | 18 / 15 / 12 | 7,532 (2,600) |
| survey-nonresponse | no: X86 (f) open; its X88 thread runs the baseline after (f) merges | | 3,610 (2,000) |
| twins-causal-inference | no: X86 (j) open; same rule | | 4,066 (2,000) |

Flag counts are grouped flags (one flag can list many cells). Every page fails all three gated
measures: the `**What this output tells you.**` opener, step numbers (28 to 59 per page), and the
main-path word budget (2.0 to 3.4 times over). No page has dropdowns, so none of the budget can be
met by moving text into Details alone; it needs cutting.

## What every review found

These hold on all eight pages, so the pilot should settle them for wave B:

- No "At a glance". The plain answer first appears near the end (an "Interpret" or Step 12 cell).
- Q5 ("which lines would you change for your own data?") was unanswerable or only partly
  answerable on every page. Pages import prebuilt protocols, policies, and laws from helper
  modules, and no cell says which lines a reader replaces.
- Library vocabulary in prose before any plain meaning: Q and g, nuisance, targeting, protocol,
  identify, rung, registry, review probe, Riesz representer, $\nu^2$, `cf_y`, `cf_d`. TMLE itself
  is never expanded in plain words on several pages.
- Readings that do not say what to look at in long summaries, especially the estimate header,
  the assessment, the refutation table, and the sensitivity outputs.
- Every tells row of the guide appears on every page; the heaviest are the bold opener, tables of
  reasons, repeated "on this draw" caveats, and digit-by-digit restated output.

The card and the three flag classes worked as written: every reviewer separated blocking terms
from tells and minor wording, and quoted cells. The extra "where: prose / code / output" field
made the library-output list possible; keep it for later rounds.

## Accuracy items the owners should check

The persona reviews are not accuracy reviews, but they surfaced these. (0b) checked the first two.

| page | cell | item | checked |
| --- | --- | --- | --- |
| sequential-offers | `protocol-reading` | prose cites fingerprint `94024dfd011817af`; the `protocol` and `identify` outputs print `91f189a988d70fec`. The prose is stale | yes: the stored outputs print only `91f189a988d70fec` |
| collaborative-tmle, cross-fitting, interventions, longitudinal | generated-outcome outputs | the printed "bias" (0.05473 beside a mean of 0.12194 and truth 0.12) is the standardized bias, bias / sd (`src/cleverly/validation/_readings.py:382`), but the output and the prose call it "bias". See [library-output.md](../library-output.md) row 2 | yes |
| cross-fitting | `title` graph table, `2cc94633` | the graph says teams ($U$) do not confound ("no $U \to A$"); the team stress-surface reading says the stress "acts at the level where the teams confound" | no; owner checks |
| interventions | `incremental-fit` | code indexes the truth as `"ate_ipsi[odds x2 vs natural course]"` beside a result keyed `"ate_ipsi[double odds vs current odds]"`; the reader cannot tell they are the same quantity | no; owner checks |
| point-treatment-tmle | `estimate`, `truncation-reading`, `refutation-reading` | one estimate printed as 0.167, 0.16658, and 0.1666 | R6 wording |
