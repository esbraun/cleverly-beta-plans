# X344 Count the columns of hazard and dose models

Opened on 2026-12-25 from the repeat plan review of [X328](../../archive/closed/2026-12-25-X328.md). Not triaged.

## Finding

The global calibration tests (`censored_pit` and the global `path_pit` rows) and the bound of a dose shift (`_sg_rows`, cell O5) cap the
covariates squared over n and count no columns, because `fitted_columns` is defined for a point treatment with arms. A model with many
columns of a few covariates stays inside those rows, and the bias that X328 caps elsewhere comes back.

Size law C at n = 2,000 has 3 covariates and sits on the cap. With 42 bounded functions of them added to its Cox models, so 45 columns and a correct model, the global test rejects .15 (survival) and .18 (censoring) of 387 fits, against a ceiling of .075 ([pit-basis.csv](evidence/pit-basis.csv), [pit_size.py](evidence/pit_size.py) with `BASIS=1`).

Since X328 the row sentences and the docs state this. The error of the calibration tests is a false alarm on a correct model. The drift of the
dose bound rests on theory and was not run.

## What to settle

1. A column count for the hazard, censoring and visit libraries and for the node models of `LTMLE`, and for the outcome and density models of a dose fit.
2. The cap. The cells ran main terms, 3 columns at 2,000 rows. The default Cox library also holds the interaction model, with 6 columns
   for 3 covariates, so a cap at the cells' value would take the verdict from the default fit. X328's fits with 20 covariates at 2,000 rows
   stayed under the study's ceiling, so a study with more columns can probably support a wider cap.
