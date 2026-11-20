# Fix-19 plan review (rev 1)

Opus, medium effort, 2026-11-20, against cleverly-tmle main 1c64e423. Verdict: **revise**.

## Blockers

1. The specified Monte Carlo test would fail. At tau 0.1113 a seeded simulation of the pooled
   model (200k draws, p = 0 at ratio <= 0) disagrees with the 31-node quadrature by about 20 SEs:
   R 4,000: 0.0712 vs 0.0817 +- 0.0005; R 20,000: 0.1360 vs 0.1531 +- 0.0008; R 50,000: 0.1679 vs
   0.1744 +- 0.0008. A 201-node rule gives 0.1513 at R 20,000, so the 31-node rule is wrong: it
   under-resolves the box-shaped cell pass function at a wide spread. At committed-scale tau
   (about 0.013) 31 and 201 nodes agree to 1e-10; the rule raises "no budget" above about 0.027
   in the reviewer's scans. With 201 nodes the NaN starts at tau about 0.04, so a node-count
   change would bring the defect back without the ratio <= 0 fix.

## Should-fix

2. "Changes no finite result" is false for one input: `calibration_pass(m, 4000, [-0.5, -0.1],
   0.95, one_sided=True)` is 0.99999993 on main (explicit coverage plus a negative spread). No
   pooled caller passes `coverage`; use it as the nonzero witness.
3. A NaN or negative tau takes the `tau > 0.0` no-spread branch and returns an optimistic finite
   value; guard tau.
4. A short `cell_pass` sequence silently drops cells (`list(cell_pass)[offset:offset+size]`);
   check lengths.
5. The audit misses sizes fixed by generation-time scripts: `tests/canonical/{ipsi,sdr}_repeated/
   pilot.py` apply the rules to summaries built at generation time and pin them; the design tests
   recompute from the pins. Check the pins against the pilot or say what the evidence is; list the
   sizes `known_score_att/regenerate.py` and `option_treatment_adjustment/regenerate.py` record.
   Re-exported aliases in `ltmle_repeated_properties.py:283-284` escape attribute patching (the
   in-function guard still covers them).

## Nits

6. The `heterogeneity_bound` guard mostly improves the message (`brentq` already raises on NaN);
   it adds coverage for inf.
7. No monotonicity problem found in `calibration_size` (R 400 to 30,000 on two pilots); bisection
   always returns a size that meets the budget.
8. `primary_replicates` with count > pilot and `mtp_study_tools.smallest_replicates` already fail
   closed; clearer messages are still worth having.

## Disposition (rev 2)

1: the pooled reading moves to a grid integral with an FFT convolution (plan step 4), tested
against simulation and adaptive quadrature. 2, 3, 4: done with tests. 5: plan audit section. 6-8:
accepted as nits; 6 kept for the inf case.
