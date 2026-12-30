# Section 3 on BASE

| Site at 3447345d | BASE | Change of meaning or order |
| --- | --- | --- |
| exceptions.py 171 | 171 | Same projection exception |
| tmle.py 13054 | 13164 | Same _fold_centring, insert helper before it |
| _repeat_draws 8722 | 8802 | Same cluster, jackknife, strata, respondent and training order. Insert new method call after strata |
| _retarget_detailed 9938 (also cited as 9984) | 10018 | Same cluster refusal before bounds |
| _submodel 10936 | 11022 | Same fold shares |
| report 10327–30 | 10411–14 | Same loop in _retarget_detailed |
| _average_over_folds warning 13215 (section 3 cites 13235) | 13325 | Same omission |
| _projection_rank.py 394,437 | 394,437 | Same empty clause. Trial duplicates it |
| CTMLE._repeat_draws 3255 | 3258 | Same parent then per-arm checks |
| bootstrap.py 164,995 | 164,995 | Same BootstrapResult and _run_draws |
| results.py 2523 | 2523 | Same derived_bootstrap |
| _validation_weights 11136, _strata.py 876 | 11222,876 | Same invariant errors |

BASE broadens constant-cell detection to continuous outcomes and numerical equality on scored rows. The ordering in bounded_status stays existing withheld status, constant cell, then out of range. Fold estimates still inherit through _carry_cell_status. No change to that order or the working-model floor.

On a copy of src, patch -p1 --batch applied all trial hunks. Offsets in tmle.py were 80, 84, 86 and 110 lines, in ctmle.py 3. See trial.txt for probes/routes.py.
