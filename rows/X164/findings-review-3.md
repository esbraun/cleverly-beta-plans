# X164 findings review 3 (inference, F5)

Opus 5.5 medium, 2026-12-09, on the uncommitted F5, checked against the A1 `summary.csv`,
`gates.json` and reader output, q05 and its per-draw csv, a q05b re-run (24 fits), the reviewer's
`probes/q05c_bounded_ic_check.py` (3 fits) and cleverly-tmle 828bb2c7. Verdict: accept with
changes; major stands. All items applied in the same plans PR.

What holds:
- The A1 and q05 numbers match the files.
- q05b reproduces.
- The code is internally consistent. The targeting loss weight and the influence curve use the
  same bounded clever covariate (`sequential.py:4247`, `:5019`; `sdr.py:374`, `:830`, `:885`).
- The derivative-zero rule in `baselines.py` belongs to the IPW and g-computation baselines only.
- The shipped SE is the standard plug-in curve at the bounded mechanism, as in R `ltmle`.
- Unbounding restores coverage by switching to a noisier estimator: SD 0.0225 against 0.0210.

| # | sev | item | applied |
| --- | --- | --- | --- |
| R1 | major | "IC omits sum (1/g - 1/g_b)(Y - Q)" names the wrong term. Adding it gives D*(g0), which overshoots (q05c: SE 0.0288, 0.0212, 0.0219 against bounded SD 0.0210). The Q half is inferred, not shown. | Root cause rewritten (R1a wording), marked inferred; formula dropped |
| R2 | major | "Same at every n" contradicts the data (0.24, 0.15, 0.108, 0.108). With a fixed bound and misspecified Q the estimator is not consistent for psi0. | Rewritten |
| R3 | minor | Dense controls 0.949 to 0.955 at 2k only; name the deficit cell; contrast trend unclear; quote "scales"; the bias pair is paired noise. | Applied |
| R4 | minor | "A fifth under-cover with no warning" is not a valid reading; q05b docstring "never" is ambiguous. | Applied |
| R5 | minor | Cumulative weights reach about 760 at t=5. | Applied |
| R6 | minor | q05 in-sample only; the default is cross-fitted. | Added a cross-fitted LTMLE arm (5 folds, R=400): 0.915 to 0.940, SE ratio 0.879 to 0.968 |
| R7 | major | Fix candidates: (a) linearized variance for GLM nuisances, (b) an n-rate default cumulative bound (point-treatment analogue 5/(sqrt(n) log n); binds on about 18%, 1.6%, 0.05%, 0% of t=5 followers at 2k to 128k), (c) refit bootstrap, (d) status downgrade when the bound binds. Recommend (b) + (d). | Listed in disposition; the choice goes to the fix plan and Eric |
| R8 | major | The pass line can be gamed by (1e-6, 1), and is inconsistent with G2. | Pass line rewritten: both arms, bias cap, small-n and near-violation no-worse checks, witness |
| R9 | none | Major stands. This is a default-heuristic inference defect (R `ltmle` parity), not an implementation bug. | Class line added |
