# Tracker

What to work on, and in what order. Each open row's state is in its own file, so the list of rows
is generated, never edited:

- **In a clone:** `python tools/tracker.py` prints the open rows, study queue, batches and recent
  log; `python tools/tracker.py X207` prints one row; `--free` lists what nobody owns, in order.
- **On the web:** [the generated tracker](https://github.com/esbraun/cleverly-beta-plans/blob/tracker-view/TRACKER.md),
  rebuilt a minute or so after each merge.

| to change | edit or run |
| --- | --- |
| a row's status, owner, next step or log | `rows/<ID>/row.md` |
| a batch's owner or status | `handoffs/batches/<letter>.md` |
| a Study queue item | `queue/<n>.md` |
| open a row with a new number | `python tools/plans.py new-row X --title "..." --owner "..."` |
| close a row | `python tools/plans.py close-row <ID>` |

[Row files](guide/process.md#row-files) has the rules. This page holds only Eric's priorities. It
changes when he changes them, not when a row moves.

**A branch from before 2026-12-22 conflicts on this page once.** Keep `main`'s `TRACKER.md`,
`handoffs/batches.md`, `archive/INDEX.md` and `archive/tracker-history.md`, and make your change in the
file the table names.

## Priority

### Cautions in place of the support label (Eric, 2026-12-31, top priority)

X412, X413 and X414 go before everything else, the S1 rows included. X412 and X413 are planned side by side. X413 merges after X412, and X414 after X413. The rule, and what no longer starts, is in [guide/cautions.md](guide/cautions.md).

### External follow-up audit (priority, 2026-12-19)

The [reviewed report](https://github.com/esbraun/cleverly-beta-plans/blob/023255edcaa11f8acd65132bd2d1354fea97a3d9/external-review/external-follow-up-audit-findings.md)
has 126 confirmed findings. Each has one row whose `scope.md` gives its original EFA ID, evidence,
first step and acceptance criteria. Claim unowned rows in this order, ahead of feature work.
Independent rows can proceed in parallel.

S1 rows come first, then S2, then the S3 and S4 rows outside a batch, then the batches of
[handoffs/batches.md](handoffs/batches.md) in letter order. `python tools/tracker.py --free` applies
this order.

Confirm each finding against current main before changing anything. Close each row with its
verification evidence and merged change, or document the existing fix and its regression check. The
original audit remains read-only on the library. Additional confirmed findings from
[the ongoing review](https://github.com/esbraun/cleverly-beta-plans/pull/1731) take new rows after
checking for duplicate causes. Keep existing row numbers and EFA IDs stable.

### Adversarial audit (Eric, 2026-12-06, first priority)

Roster approved by Eric 2026-12-06 21:46Z ("Approve, audits first"): in-flight rows keep their threads but take compute only after wave 1 is staffed. Eric asked for a broad
adversarial sweep of every estimator, refutation, sensitivity analysis and plot: broken behavior
against what the docs, labels and catalog promise, and unusable slowness at 100,000+ rows and
100+ features with a scalable learner. Plan, checklists and thresholds:
[external-review/library-audit-2026-12-06/](external-review/library-audit-2026-12-06/README.md);
roster X145 to X183 in its `roster.md`. The audit rows rank first. Their
confirmed blockers and majors join the fix table as `<ID>-F<n>` entries (`fix:` lines in `rows/<ID>/row.md`); the scaling rows
take the audit's 100k x 100 evidence per chokepoint (plan section 7).

### Fixes first (Eric, 2026-11-11)

After the work in flight finishes, the fix rows take threads and study compute before any feature
row. Runner briefs for fix studies are headed "PRIORITY: fix study". A feature row starts only when
every unblocked fix row has a thread. A defect that a fix thread finds outside its own cells joins
the fix table at the rank its harm sets.

Within the fixes, confirmed defects come first, then intervals that cover below 0.90 in ordinary data
without a [caution](guide/cautions.md), then those with one, then test-design faults. A red cell closes only by its
owner's acceptance in the roadmap's Red-cell owners table. Prefer a correction that improves the
interval users get, with its own registered study, over a rerun at a larger size. The red-cell
rule holds: no margin, law, budget or cell changes to pass a test.

Not scheduled as fix work: owners whose reading finds no defect and whose interval errs wide or
already reads experimental or refused. They close only when their study regenerates for another
reason: `X19-competing-calibration`, `X13-finite-sample`, the three `X26-` owners,
`mtp-point-calibration`, `mtp-pricing-learned-density`, `mtp-longitudinal-limits`,
`X92-paired-conservative`, `X45-finite-sample`, `X39-below-tail-size`, `X16-plugin-variance`,
`RM18-fixed-weights`, `X41-negative-control` (a declared negative
control), `adaptive-iptw-flexible-learner` and `X20-bootstrap`.
`F18`, `F19` and `F27` need new theory and stay future investigations.

### Scaling at wide p (Eric, 2026-12-03, priority)

Eric asked where 1M rows with several hundred features breaks down and called the resulting rows
priority. They rank below the adversarial audit and the fix table, and ahead of the feature rows. Each
takes the audit's 100k x 100 evidence for its chokepoints as it is filed (audit plan section 7),
confirms the 1M x 500 diagnoses, and writes a comparison plan under the scaling review procedure. Findings and clean passes:
[external-review/scaling-review-2026-12-03/](external-review/scaling-review-2026-12-03/README.md).

The `scaling:` line of a row gives its rank.

### Features after the fixes (Eric, 2026-11-05, updated 2026-11-11)

Rows are scored for routine use by four audiences: marketing, clinical trials, policy and
performance evaluation, and applied economics. Reach (0 to 4, counts twice), default path (0 to
2), unlocks (0 to 2), readiness (0 to 2) and cost (0 to 1). A dependency goes first; a wrong
published number jumps the queue; a missing comparator never lowers a score; readiness and cost
order rows within a tier only.

The `feature:` line of a row gives its rank. X144 waits for new rows to reopen. On demand, when a user or a
higher row needs one: X10, X28, X36, X50 to X53, X55, X57, X58, X60 to X66, X7 comparator and follow-ups, X78, X82 remaining parts, X85, X87, X92 remaining requests, X95, X98, X105.

### Proposed, waiting for new rows to reopen

- Harness: offer R1's control-variate SE-ratio leg (R1 plan rev 8, 5.1; implemented in cleverly-tmle `tests/studies/riesz_sizing.py`) in `guide/studies.md` "Sizing" and method-benchmarking for any study with an exact efficient influence curve. Open question: opt in per study, or replace the empirical leg where available. Existing verdicts are not moved. Origin: R1 rev 8, adopted for R1 by Eric 2026-11-30; the coordinator raises it with Eric.
