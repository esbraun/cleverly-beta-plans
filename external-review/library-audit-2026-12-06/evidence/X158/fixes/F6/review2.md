# X158-F6 plan review 2 (Opus medium, independent), 2026-12-10, on Rev 3

Verdict: ready after fixes. Findings and how Rev 4 answers them:

1. [major] Floor 60 came from twin dropping out of the per-pair reading (<100 fits rule; at F = 60
   twin (0.8, 4.0) keeps 20 supported fits covering 0.85). Fix: per-law node-Kish band rule,
   inconclusive (MCSE > 0.01) blocks. **Done**: `floor/band.py`, plan "Floor reading"; 60 stays,
   now provisional, decided by the acceptance study.
2. [major] Residual shortfall is one-sided (lower-tail misses 6.4-7.8% vs 0.3-0.6% at dose 4.0;
   estimate-SE correlation 0.69-0.75); twin reads the same with true g; node Kish does not order
   it within twin. **Done**: twin bullet corrected; one-sided rates in band reading and acceptance;
   docs state supported coverage ~0.92-0.93 at node Kish 60-120 with lower-tail misses. A
   skew-aware interval is noted as a new method, outside this fix (no new rows during the 0.2.11
   push).
3. [major] Acceptance study: twin and strata missing, 1,600-replicate cells cannot confirm, same
   seeds as the floor. **Done**: fresh seeds, all laws incl. twin and strata, added near-floor
   doses, R sized to >= 900 fits per band and A1's count rule, inconclusive is not acceptance,
   re-measured floor confirmed on further fresh seeds.
4. [minor] Nuisances are near-oracle, not fitted. **Done**: relabelled; registered regeneration
   reads node-Kish 60-75 pairs explicitly.
5. [minor] MSM probe evidence weak (non-cross-fitted Q, true g, reimplementation, raw data not
   committed; equivalence needs consistent Q). **Done**: data in `msm-resid/data/`; wording
   qualified; library-path check before the switch, with fallback to Y - Q*.
6. [major] MSM switch underspecified in code. **Done**: `initial` argument on the continuous path,
   discrete MSMs keep Y - Q*, meaning of initial Q under cross_fit=False and fold targeting;
   residual mutation test kept.
7. [minor] Tests: bounded-shift scales, quadrature int w^2, node-Kish fixtures, support_floor.
   **Done** in part A tests.
8. [minor] Re-pin and line refs; name F2's study. **Done** (main a38fe65f;
   `tests/canonical/npcausal_stratified_incremental`).
