# Confirming review 2 (Opus medium, 2026-12-20) of plan rev 2 and the reworked tool

Verdict: ready for the step-2 dry-pass brief once M1 and m1 are fixed. M2 to M5 must be fixed
before step 4. B2, B1 (rows and extras), M1 (direction) and M4 of review 1 were confirmed
resolved, and the trace works as designed at one job.

| id | finding | answer (rev 3) |
| --- | --- | --- |
| M1 | the property-failure comparison was dead: `replicates` is `;`-joined, so `_below` returned None | `_failures_below` explodes `replicates` and filters below K; the two sides are compared with `_compare` |
| M2 | `hunks` missed rare calls into changed functions that were never entered, changed class bodies and signatures, and driver-only paths | names are followed (distinctive ones; generic ones are listed for audit); class, assignment and signature changes are followed; changed driver files are listed |
| M3 | lines run in worker processes escaped the trace; a non-editable install could clear every study | spawns are recorded and the trace is then marked incomplete (the study re-runs); `run` refuses a `cleverly` imported from outside the tree |
| M4 | the extra-column control was vacuous (its baseline was already moved), and the hunk control was synthetic | each control needs an equal baseline and the same cast; the `hunks` control runs on a real scratch commit at step 4 (plan 3) |
| M5 | classification was not gated | `committed --expect-head C --base D --audit --aa` gates on head, trace, hunks plus audit, controls and A/A |
| m1 | `_equal_column` raised on an integer against a fractional float | it compares as floats with exact equality |
| m2 | a pure deletion marked the wrong line | both neighbours are marked, and a deletion inside an entered function is always listed |
| m3 | the meta did not hold `jobs` or the `uv.lock` hash | both are added and checked on resume |
| m4 | a missing `implementation` column raised | guarded |
| m5 | the `hunks` base: D rather than each manifest head | kept as D. The dry pass shows each record equal at D on its replayed replicates, and D..C is what can move them after that. Drift between a manifest head and D on rare branches is a pre-existing gap, noted in plan 8 |

The audit checklist for the step 4 review is in plan section 3.
