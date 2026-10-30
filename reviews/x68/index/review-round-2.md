# X68 item Z review, round 2: examples index, examples contract, family table

Reviewed: `git diff 06c51df9 fadac669` in `/home/user/cleverly-tmle`
(`docs/examples/index.md`, `docs/README.md`, `docs/development/example-notebooks.md`), read
against the notebooks in `docs/examples/` and the generators in `src/cleverly/datasets/`. M4 and
P1-P10 are deferred to the notebook PR (item U) and are not counted here.

## Verdict

**REVISE**, for one sentence. The sentence I proposed for m12 in round 1 is false for one of the
two tutorials it names. Everything else is fixed as asked or acceptably.

## Round-1 findings

| finding | status | note |
| --- | --- | --- |
| B1 (index part) | fixed | Hedge text as proposed. At `fadac669` the three notebooks still lack the backlink: point-treatment-tmle and survey-nonresponse link `cv-tmle.md`, not `point-treatment-tmle.md`; sequential-offers links `method-evidence/sequential-baselines.md`, not `technical-reference/sequential-baselines.md`. The hedge is true. |
| M1 | fixed | As proposed. |
| M2 | fixed | Matches population-impact cells 0, 1, 28 ("a primary-care visit within 7 days", `intermediate=` set to yes). |
| M3 | fixed, reworded | Split into scores and events. Each variant checks: top-box (population-impact), "stay home for 30 days" (treatment-rules), "on a scale of 0 to 100" (model-based-over-time), "day 30, 60 and 90" (discharge-to-readmission). See nit N2. Variations row as proposed. |
| M5 | fixed | -0.006 and 0.142 match randomized-pilot cells 0, 5, 8. "Differed by risk group" matches cell 0 ("offered navigation mostly to high-risk patients"). |
| m1-m6 | fixed | As proposed. Day 30, 60 and 90 and dropout match discharge cell 0. |
| m7 | fixed | Both edits applied. |
| m8 | fixed | As proposed. |
| m9 | fixed | True: `make_weekly_orders` returns no chance column (cell 5 prints the 14 columns), the page fits offer models (cells 18, 30, 38), and tracking-consent withdrawal censors (cell 11). |
| m10 | fixed | Caption renamed. Sidebar order now matches the table order in both groups. |
| m11 | fixed | Prose lines now wrap at 100; only table rows run longer. |
| m12 | **not true as written** | See R1. |
| m13 | fixed | As proposed. |
| m14 | fixed | As proposed. |
| m15 | fixed | As proposed. |

## R1 (required). `docs/README.md:44-45`, the m12 sentence

> The offers and weekly-orders tutorials use the retailer's weekly sends and weekly orders, a
> repeated outcome the health program does not record.

This is true of weekly-outcomes, not of sequential-offers. Sequential-offers has one outcome, a
full-price order in week 4 (`src/cleverly/datasets/offers.py:1-8`, notebook cell 1: "$Y$ the
week-4 order"). What the retailer gives that page is three offer types each week, drawn at random
with logged chances. The error is mine from round 1. Replace the sentence with:

> The weekly-orders tutorial uses the retailer's weekly orders, an outcome recorded every week,
> which the health program does not record. The offers tutorial uses its three offer types, each
> drawn every week with a logged chance.

## Nits (optional)

**N1. `docs/README.md:20`, "Three of them do not yet link back."** "Them" can be read as the
entries, which are the subject of the sentence before. Use "Three tutorials do not yet link back."

**N2. `docs/examples/index.md:53`, "Others count events".** None of these outcomes is a count;
each is whether an event happened by a day. Use "Others record an event:".

## Writing check

No new paragraph exceeds six sentences. No em dashes, boilerplate openers or page narration were
added. The index additions use plain words for the data-scientist reader (m5's rewording removed
"time grid" and "team-robust"). The README and family-table text suits contributors.

I did not run `nox -s docs` or the prose ledger in this round.
