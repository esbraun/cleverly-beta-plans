**Verdict: implement.** N1, N2 and N3 are closed. The rev 2 minors m1 to m7 and nit n1 are closed. Rev 3 adds no blocker and no major. Fold the four minors and three nits below into the plan text, or into the row's first commit, before the code they describe.

# X40 plan, rev 3: closure check

Reviewer: the adversarial review session (rounds 1 and 2: `X40-plan-review.md`, `X40-plan-review-rev2.md`).
Scope: the closure of N1 to N3 and the rev 2 minors, the text that rev 3 adds, and a spot-check of the rev 3 probes.
New probes: `reviews/x40/review-rev3/` (three scripts and their logs, each under 10 s).

## 1. Closure table

| finding | status | evidence |
| --- | --- | --- |
| N1 (R-b4 misses list prices) | closed | Rules (A), (B), (C) are in 1.2 R-b4 and 2.3. The check runs only where a branch moves a dose. The 50-point list law is refused in 1.000 of draws at n = 2,000 and 10^5, and the cent-rounded dose is refused in 0.000 (re-run, below). Rev 3 has no aggregate rule. See m-a. |
| N2 (R-b4 blocks the exact witnesses) | closed | See section 2. The seam gates the refusal only. The exact grids are rows (`N = 2048`, `discrete_law_longitudinal_mtp.py:67`; `N = 2000`, `discrete_law_policy_point.py:34`), and each dose holds at least 1/8 of the rows, so (C) refuses them at the default. T-s1's third assertion therefore holds. T-b9 adds the all-atom exact test. |
| N3 (ratio half of the M3 argument) | closed | See section 3. |
| m1 (d) wording, bounded ratio | closed | Lines 405 and 409. The outcome is named at the last node, and the bounded ratio stays under `dr_condition`. |
| m2 references locator and read status | closed | Lines 28 to 31 and 420. |
| m3 ACF source, misspecified feature set | closed | Lines 300 to 309. T-e4 (line 535) uses `["W"]` at node 2. |
| m4 per-arm contingency | closed, with nit n-a | 5.2 item 3, lines 669 to 672. |
| m5 kernel bias at n = 2,000 | closed, with nit n-b | Lines 376 to 382. The quadrature rule is declared before the pilot. |
| m6 tilt the W law | closed | T-e4 (i) tilts the `W` law. |
| m7 budget | closed | 164 s × 2,000 = 91.1 CPU-h. 164 s × 6,400 = 291.6 CPU-h. 9.5 + 91 + 292 + 32 + 5 = 429.5 CPU-h, and the range is 410.5 to 501.5 CPU-h. The 3,000-draw alternative gives 136.7 + 255.1 = 391.8 CPU-h. All of these match lines 803 to 813. |
| n1 closed moved piece | closed | Line 169: `(−∞, c − δ]` shifted. |

## 2. The N2 seam

| claim | check | result |
| --- | --- | --- |
| No public surface names `_ATOM_CHECK` | `cleverly/longitudinal/__init__.py` re-exports `LongitudinalData` from `.data` and nothing else from that module. `grep -rn "import \*" src/cleverly` finds no match. | Holds. An attribute of a Python module is always writable, so "unreachable" means "no public name". T-s1's `inspect` walk tests exactly that. |
| The exact tests still run the shipped ratio code | The seam gates `_refuse_undeclared_atoms` only (lines 488 to 490). With no declared atoms, the fits take the no-atom route: `PolicySet.evaluate`, `_continuous_node_ratios`, and the closed forms, which T-b6 pins to 1e-12. | Holds. |
| "The point fit reads the same constant" and "nothing else reads it", plus T-s1's "one reader in `src/`" | These two sentences conflict unless the point fit calls `_refuse_undeclared_atoms`. Also, `grep -rn "from \.\.longitudinal" src/cleverly/estimators src/cleverly/interventions` finds no match: today no point-layer module imports `longitudinal`. | See m-c. |

## 3. N3, Powell J, the five-fold cells, and sizing

- **N3.** The density-route ratio at `θ_n` has no shift. Its remainder is `∫(r̂(θ_n) − r_0(θ_n))(m̂(θ^(−k)) − m_0(θ_n))`. The ratio error is the density error only. The regression shift is `O_P(n^-1/2)` in L2, so the cross term is `o_P(n^-1/2)`. On the classifier route, write `Δr = r(θ^(−k)) − r(θ_n)`. `Δr` is `O_P(n^-1/4)` in L2. Its product with an `o_P(n^-1/4)` regression error is `o_P(n^-1/2)`. Its product with the `O_P(n^-1/2)` regression shift is smaller still. The sup-norm alternative gives the L1 bound `O_P(n^-1/2) · o_P(1)`. Both stated conditions suffice. T-e7, M-e7 and M-e9 instrument the split.
- **Powell J.** The plan writes `(2 n h_n)^{-1} Σ 1{|A_i − β̂'H̃_i| ≤ h_n} H̃_i H̃_i'` with `h_n = C n^{-1/3}`. This is the box-kernel estimator of the relayed ACF notes (p. 11). Then `n h_n² = C² n^{1/3} → ∞` and `h_n → 0`. Law Q has bounded features, so `E‖H̃‖^4 < ∞` holds. The sign of the curve is correct. The subgradient condition `P_n (q − 1{A ≤ b'H̃})H̃ = 0` has the derivative `−J` in b, so `√n(β̂ − β) = J^{-1} G_n[(q − 1{A ≤ β'H̃})H̃] + o_P(1)`. That matches the plan's `+J^{-1}H̃(q − 1{A ≤ β'H̃})`. The minus sign in the relayed eq. (23) is a sign convention or a relay error, and the plan does not inherit it.
- **The five-fold law-Q cells.** Line 765 holds the density-route cell, and line 766 holds the classifier-route cell. Both are inside the term-dropped control family (line 771). The arm count is 3 + 3 + 3 + 1 + 1 + 1 + 2 + 2 + 2 = 18, which matches the plan's 18. The two new arms cost 10 + 15 = 25 s, and 139 + 25 = 164 s.
- **R from 6,000 to 8,000.** `pilot_rev3.py` reproduces the log byte for byte: `diff` exits 0 and prints nothing. The log gives `R=6000 (per-cell 0.998, FW 0.962)`, `R=6400 (... FW 0.954)` and `R=8000 (... FW 0.952)` for 18 arms, a pilot of 2,000 per arm, and `tau_UB80 0.0102`.

## 4. Probe spot-check

| probe | command (copy in scratch, scratch since deleted) | result |
| --- | --- | --- |
| `rev3/atom_check.py` | `.venv/bin/python -I atom_check.py > atom_check.out; diff atom_check.out reviews/x40/rev3/atom_check.log` | identical, 6.2 s |
| `rev3/pilot_rev3.py` (path edited to the copy) | `.venv/bin/python -I pilot_rev3.py > pilot_rev3.out; diff ...` | identical, 1.7 s |

Nit on the probe: the docstring of `pilot_rev3.py` still says "rev 2".

## 5. New findings

### m-a (minor): (A) is a per-atom test, and rev 3 drops the aggregate rule without a disposition

The rev 2 remedy for N1 asked for a local-excess rule and an aggregate rule. Rev 3 has only per-value rules. On an unrounded record, (A) needs about 13 rows on an atom at every n (`detect_limit.log`: `c*=13` at n = 2,000 and 10^4, `c*=14` at 10^5, `c*=15` at 10^6). A law with many small atoms therefore escapes, whatever their total mass.

`.venv/bin/python -I reviews/x40/review-rev3/many_atoms.py`:

```
200 list points, 0.2% each, unrounded      n=  2,000: rev 3 (A or C) 0.020; aggregate 0.775 of 200
200 list points, 0.2% each, cent-rounded   n=  2,000: rev 3 (A or C) 0.000; aggregate 1.000 of 200
100 list points, 0.4% each, unrounded      n=  2,000: rev 3 (A or C) 0.995; aggregate 1.000 of 200
null: cent-rounded, no atom                n=  2,000: rev 3 (A or C) 0.000; aggregate 0.000 of 200
null: 0.015 grid, no atom                  n=100,000: rev 3 (A or C) 0.000; aggregate 0.000 of 20
```

In this law, 40% of the mass is on atoms, and rev 3 refuses it in 2% of draws at n = 2,000. The fit stays doubly robust: the binned ratio converges to a law, so a consistent outcome regression keeps the point estimate consistent. For that reason, this is minor and not major. Pick one remedy and write a disposition.

- **Remedy 1.** Add an aggregate rule. The probe's candidate is a Pearson dispersion of the counts against `λ(v)`, `z = (X² − k)/√(2k) > 6`. It refuses the 200-point law in 0.775 (unrounded) and 1.000 (cent-rounded) of draws, and it refuses the two null laws in 0.000. Its null calibration is crude, so the design test should fix it. On an unrounded record, any tie at all is already a signal.
- **Remedy 2.** State the gap in the `evidence.md` row (line 862): "rule (A) misses each atom with fewer than about 13 rows, and the number of such atoms is not bounded."

### m-b (minor): on a rounded record, the detection limit shrinks only as n^-1/2, so the line 236 to 238 argument holds per atom and not uniformly

Line 237 says that refusal "tends to 1 as n grows, which is when the bias would matter". That is true for a fixed share. On a cent-rounded record, `λ(v)` grows with n. The smallest share (A) detects at the mode is about `0.33/√n` (`detect_limit.log`: `x sqrt(n)` is 0.43, 0.37, 0.33 and 0.32 at n = 2,000, 10^4, 10^5 and 10^6). An undetected atom therefore carries a bias of the same order as the standard error at every n. On an unrounded record, the limit is about 13/n, and the bias is `o(n^-1/2)`.

Change the docs row and line 236 to give the limit in rows: about 13 on a record with no ties, and about `λ + 6√λ` on a rounded record. State that on a rounded record the undetected share scales as `n^-1/2`. The 0.225 figure is a power for one law at one n, not a detection limit. Keep it as an example.

### m-c (minor): put the seam where both fits already import, and read it at call time

The point fit must not import `cleverly.longitudinal.data`. Section 2 shows that no module under `estimators/` or `interventions/` imports `longitudinal` today. `longitudinal` already imports from `interventions.policy` (`regimen.py:77`), so the reverse import risks a cycle.

- Put `_refuse_undeclared_atoms` and `_ATOM_CHECK` in `interventions/policy.py`, beside `_TIE_EXCESS` (157) and `_check_ties` (1258).
- Both fits call the function. The function reads the constant by module-global lookup.
- `from ... import _ATOM_CHECK` would bind a copy that `monkeypatch.setattr` does not change. T-s1's "one reader" then holds literally.

### m-d (minor): T-b8 does not isolate (B), and (B) can refuse a continuous record

`.venv/bin/python -I reviews/x40/review-rev3/rule_isolation.py`:

```
grid 0.05 n=2000: (A) 0.000  (C) 1.000  (B, k<320) 1.000
grid 0.02 n=1000: (A) 0.000  (C) 0.000  (B, k<320) 1.000
grid 0.015 n=2000: (A) 0.000  (C) 0.010  (B, k<320) 0.000
```

T-b8's "(B) refuses a 0.05 grid at 320 bins" passes without (B), because (C) refuses that law in 1.000 of draws. The same holds for the list law at n = 2,000, where (C) gives 1.000 (`atom_check.log`). Make each rule's witness a law on which only that rule fires, with a rate above 0.99, and assert the rule's `{excess}` text. For (B), the 0.02 grid at n = 1,000 qualifies. Add one mutation per rule, M-b6a to M-b6c, beside M-b6.

As written, (B) also refuses an unrounded continuous node whose at-risk count is below the bin count, for example 300 at-risk rows against 320 declared bins. The message then calls the record a grid. Fire (B) only when the record has ties (k < at-risk rows).

### Nits

- **n-a.** Line 671 labels 0.046 and 0.054 as `σ_P`. They are the band half-widths `2.576 σ_P + 0.01`; the `σ_P` values are 0.0138 and 0.0169.
- **n-b.** The m5 rule (lines 380 to 382) halves "Silverman's bandwidth" when the bias exceeds 1%. `J_t` uses Powell's `C n^{-1/3}`, so state J's fallback separately.
- **n-c.** Rule (A) does not say how it handles the edges of the support. The probe averages over the neighbours that exist. Write that rule into 1.2. Also say which `{excess}` text the message uses when two rules flag the same value.
