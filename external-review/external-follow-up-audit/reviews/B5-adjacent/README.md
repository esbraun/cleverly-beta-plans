# Independent review of B5-201

**Confirmed, S1.** A supported estimate and its interval belong to the wrong time. The time column remains exact and there is no warning. A decision at a 10% treated relapse risk would switch sides even if the analyst checked the entire pointwise interval.

On Windows 11, Python 3.13.18, library commit `e42b72ba6b8aea7dde178f4c02ab8eb85654a62e`, I ran the following from the plans checkout with seed 51219 and OpenBLAS, MKL and OpenMP each limited to one thread.

```powershell
../efa-env/Scripts/python.exe -B external-review/external-follow-up-audit/probes/B5/journey.py 1000
../efa-env/Scripts/python.exe -B external-review/external-follow-up-audit/probes/B5/adjacent_status.py
../efa-env/Scripts/python.exe -B external-review/external-follow-up-audit/reviews/B5-adjacent/observe.py
```

With 1,000 patients and influence-curve variance, the first treated relapse risk was 0.120264 at one-second spacing and 0.078627 at ten-second spacing. With 2,000 patients and default variance, all twelve rows read `supported` in both fits. The ten-second control returned twelve distinct keys and the one-second case returned six. Both warning lists were empty. The control moves the third event time nine seconds later. It changes spacing, keeping time units and event order fixed.

To rule out a real change in the fit, [observe.py](observe.py) records each estimate returned by the original constructor within **one** fit at one-second spacing. It returns the same object unchanged. Both horizons survived as distinct numeric values. I selected each one separately from that fit.

| Seconds | Treated relapse estimate and interval as constructed | Reported by `curve(times=(time,))` |
| --- | --- | --- |
| 1,209,600 | 0.080032 [0.064758, 0.098529] | 0.119964 [0.101248, 0.141595] |
| 1,209,601 | 0.119964 [0.101248, 0.141595] | 0.119964 [0.101248, 0.141595] |

Both objects read `supported`. Direct lookup returns the second object by identity. [The name formatter](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/src/cleverly/survival/result.py#L856-L879) gives both times `1.2096e+06`. The assignment `out[name] = build(...)` at lines 1091–1096 replaces the first estimate. Lines 1357–1358 and 1392–1403 read the same key for both rows, contrary to [the promise of risks at the target times](https://github.com/esbraun/cleverly-tmle/blob/e42b72ba6b8aea7dde178f4c02ab8eb85654a62e/docs/technical-reference/continuous-time-survival.md#L565). Use exact time identities and lossless parameter names, with a check for duplicate keys.

The section 4 scope, refusal, evidence, cost and continuous-survival pages give no minimum spacing or significant-digit limit. The in-sample, two-cause, unrestricted route is documented at lines 1152–1155 of that technical reference. X170-F1 through F4 address invalid inputs, settings and scale. Earlier analogues are X157-F5 (rounded incremental factors, refused), X159-F4 (modifier names merged) and CDR-004 (approximate dose lookup). None reports the survival overwrite. This is a deterministic comparison within one fit. No coverage inference is needed.
