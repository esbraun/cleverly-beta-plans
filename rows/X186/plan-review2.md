implement

X186 rev 2 at plans main `b333ba907810f3e247cbdcd6d84a2ad68dbce5e3`, library `fbfcb13694e7ea7b97a41133b30e1a111b7b2ddd`. Blocker 0, major 0, minor 0, nit 0.

| Changed claim | Verdict |
| --- | --- |
| Prior blocker, measured procedures | No finding. Verified the section 0 constructor, property, case and replay ranges. The derivative factory passes ALPHA for both penalty paths and all C10 cases. The C09 Python cases inherit TMLE's default (ctmle.py:2099, tmle.py:1822). Comparator and witness settings do not transfer. _support_rows.py:194 merges overrides into defaults, preserving other axes. |
| Prior major, exact scalars | No finding. methods.py:776–780,1921 admits and forwards Real values. Exact widening or ratio preservation before equality and bypassing _option for this key avoids both mixed equality and repr conversion. Both measured values have adjacent and rounded-alias negative controls. Keep the solver input intact. |
| Explanation and testing | No finding. _support.py:3319–3368 takes the first minimum and 3386–3438 can hide fit-only options. Both directions, reversed ties and public rendering are covered by the plan. _summary/_estimates.py:160–194 retains the bare keyword. test_support_rows.py:229–241 checks case identity. |
| Evidence and documentation | No finding. collaborative-tmle.md:529–534 gives the earlier reading. The current counts below agree with method-evidence/ctmle-derivative.md:60–83. Preserve the historical limit (_support_rows.py:2928–2930, support_dispositions.py:85–87) separately from the current verdict. The roadmap's Fix-3 account at docs/roadmap.md:607 is historical. No result-determining change or study rerun. |
| Retargeting, plots, assessment and nuisances | No finding. tmle.py:8640 reuses regimes. Carrying learning exposure preserves the procedure classification. No new operation or theory claim. LogisticRegression and the constant DummyRegressor are existing study fixtures. The C09 treatment candidates belong to the selection procedure. No new learner, nuisance tracking, certification or change to user validation. |

Read-only checks from the library root

```powershell
.venv/Scripts/python.exe -B -c "import numpy as np; print([float(np.float32(x)) for x in (.9995,.995)])"
# [0.9994999766349792, 0.9950000047683716]
.venv/Scripts/python.exe -B -c "import pandas as p; d='tests/canonical/ctmle_derivative/'; print(p.read_csv(d+'performance-tests.csv').passed.value_counts()); a=p.read_parquet(d+'replicates.parquet'); print(a[a.scenario=='binary_declared_pair'].groupby('implementation').covered.agg(['sum','size']))"
# True 6
#                            sum  size
# cleverly-ctmle-derivative  743   800
# r-ctmle                    742   800
```

No findings on the remediation diff from `b48af9ebd774`. No open questions.
