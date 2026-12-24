Needs another review. 2 blockers, 0 major, 1 minor, 0 nits.

Static review of codex/x314-treatment, 3a4cb29c29c..04b0e427194, limited to the two new helpers and their tests against [rev 7](targeting-repair.md). No test runs or simulations. Keep the existing hold.

## Verified, no finding

- Binary response as an upper-arm indicator, multi-arm response as original labels, stratum-major then term-major designs, arm-major coefficients and absence of renormalization match the targeting interfaces. A four-in-ten fit from .3 carries its coefficient onto the new offset and design. Numeric carry clipping applies even after an interior production step.
- Independent block likelihood checks, the bounded failure flag, the final mapped proposal check, zero-information returns and the full sample score divisor are preserved. The caller must supply only required carry rows and actual arm labels to path diagnostics, even when the binary solver takes indicators.
- Frozen entry copies, exact percentile mass crossing, inclusive ties, complement groups and retention of all groups on veto match the plan. No shared test, exemption, threshold, support claim or learner choice changed.

## B1. Blocker. Threefold displacement can pass in both directions

In src/cleverly/fluctuation/_treatment_path.py lines 93–94, 137 and 154–172, compensation starts after each product rounds. Give one binary evaluation stratum one row of weight 4m, m = 2^-1074, with upper entry 3/16 and return 13/16. Other strata can have ordinary weights. In this stratum the upper masses round from .75m and 3.25m to m and 3m. The lower masses do the reverse. Both comparisons allow equality although the actual ratios are 13/3 and 3/13. The path can also falsely veto unchanged entry when a positive baseline rounds to zero. K at line 158 shares the accuracy problem for tiny weights.

Even with normal products, weights (1, 2^-60), tied upper entries (.125, .125) and returns (.375, .5) lose a strict excess in the final sums. All upper slices include both rows. The lower arm remains safe.

Compare weighted sums with exact dyadic products and sums, at least as a fallback whenever rounded bounds cannot settle either inequality. Compute ratios and K in units that retain tiny groups. Test both examples in test_treatment_path.py and preserve exact equality.

## B2. Blocker. The original floating score can miss after block assembly

In src/cleverly/fluctuation/_treatment_fit.py lines 183–204 the block checks use compressed positive rows and local columns. The full mechanism_score is then checked only for finiteness. Its reduction order can differ even on a correctly blocked design.

Take three arms, one term, two strata of eight and two rows, unit weights and tolerance 1e-10. For the first arm use p=.5 and indicators (1,1,0,0,0,0,0,0) in stratum zero. Its column there is (2L,2,2L,2,0,0,0,0), L=2^54. Set all other columns to zero and keep all probabilities interior. At identity the contributions are (L,1,-L,-1,0,0,0,0). The exact sum and the contiguous eight-row pairwise sum are zero. The projection is zero and all margins are positive. On NumPy's strided sequential reduction of the reassembled two-column design the sum is -1, so a successful return can report a score of -.1. The exact certificate does not replace the separate floating check required by rev 7.

Check the original full-layout floating reduction against the prescribed absolute threshold before consumption. Fail closed without reselection on a miss. Add a test in test_treatment_fit.py pinning that a successful result cannot carry an above-tolerance original score, with a forced finite score miss for portability.

## M1. Minor. A missing fitted stratum disappears from the path

In src/cleverly/fluctuation/_treatment_path.py lines 65–77 only observed codes create populations. A training complement or evaluation population containing code 0 alone in a fit with codes 0 and 1 omits every code-1 group. Rev 7 requests explicit unevaluable records for empty groups within each fitted stratum. Accept the fitted code set from the caller, build empty indices for omitted codes and test that their eight records per arm have zero mass and no R or K.

## Response

| Finding | Adoption |
| --- | --- |
| B1 | 18f5153dacd certifies weighted comparisons, including strict excess beneath the rounding resolution and tiny products. |
| B2 | adc96227eba verifies the actual full-layout score after assembly. Added the cancellation and forced miss controls. |
| M1 | 18f5153dacd accepts n_strata to include missing fitted codes and handles unavailable reference bounds. |

After remediation 42 deterministic step and fit fixtures passed at adc96227eba
and 12 path fixtures at 18f5153dacd. No simulations or cloud launch.
