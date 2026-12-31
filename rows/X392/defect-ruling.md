# X392: the last reading of the registration, and the route of the 48 reds

**Cleared at `f8ff4d30`, 0 blockers, 0 majors. The 48 reds show no defect. They stay below their entries with
owner `X54-estimand-floor`, and nothing is declared or run again.**

The plan (lines 332 to 339) sends a red that misses the calibration exception to a review of a suspected
defect. This is that review. It reads the fresh fits (400 draws, 16 designs) and the committed record.

| suspicion | check | result |
| --- | --- | --- |
| The interval itself is wrong | `rule.py` in [evidence](evidence/defect-ruling): give each withheld draw of the 48 cells the interval it would have reported, on t with J - 2 degrees of freedom, the most that a clustered estimate gets here | Every cell covers at least .925 (mean .969). None is below .90, against 48 in the record. The withheld intervals alone would cover .931. The misses are the withholding |
| X392 causes it | Same script on the code before X392 | Mean .970, minimum .925, the same picture. X392 moves the coverage of the 48 cells by .0015 |
| The clustered variance is wrong | `variance.py`: the variance rebuilt from the reported influence curve and the cluster sizes by the documented delete-one-cluster formula, 10 draws of each design, 1,280 estimates | Equal to rounding on all |
| The influence curve is wrong | [Review of the build](independent-review.md) and the exact derivative test on 24 atoms | Agrees with a separately written rule within 3e-15 SE |
| The shortfall of the SE does not vanish | Ratio of mean SE to empirical SE over the 504 positives, shown draws, median by clusters | .927 at 6, .947 at 10, .969 at 15, .994 at 39. It vanishes. Passing cells show the same shortfall |
| Bias, solver, harness | [Close report](registration-close-report.md) | No bias failure. In the fresh fits the same three fail before and after X392. The record misses 172 of 384,000 estimates. Hits recount |

So the safeguards of X319, X336 and X343 withhold intervals that would mostly have covered. That is their
declared cost at very few clusters, and the entry rule already prices it: the entries come out at 9 and 10,
which are the shipped ones.

Limits: `rule.py` reads 400 draws a cell, so a cell's coverage is known to about .03. The degrees of
freedom of a withheld interval are not in the fits. J - 2 gives the shortest interval of those possible, so the
check leans against this ruling.

## Reading of f8ff4d30

- The diagnosis was rebuilt from the raw fits and equals the committed `reading.csv`.
- The rule for the degrees of freedom on the page agrees with `inference/cluster.py`.
- After a merge of main: static tier 12,421 passed, the tests of this study 74 passed, documentation build
  with `-W`, ruff, mypy and the docs check pass.
