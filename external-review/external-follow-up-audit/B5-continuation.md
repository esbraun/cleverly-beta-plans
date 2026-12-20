# External follow-up audit findings

- Auditor: Codex, GPT-6
- Date: 2026-12-19
- cleverly-tmle commit: e42b72ba6b8aea7dde178f4c02ab8eb85654a62e
- PyPI version checked: see A. Continuation uses pinned 0.2.11 source.
- Machine: Windows 11 build 26300, 10 cores / 16 logical processors, 31.7 GiB RAM. Python 3.13.18, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1, scikit-learn 1.10.0. OpenMP, OpenBLAS and MKL threads 1, serial fits.
- Time spent: shared session, see consolidated report. Workstreams run: B5 continuation.

## Summary

Default cross-fitting can reverse the direction of the reported day-14 effect in the collision already filed as B5-201 / EFA-014. Keep that ID. The following single fixed table supplements the earlier in-sample example.

## Journey reports

### Additional evidence for B5-201 / EFA-014

Run `python -B external-review/external-follow-up-audit/probes/B5/horizon_identity.py` from the plans checkout. See [source](probes/B5/horizon_identity.py) and [observed output](runs/B5/horizon_identity.txt). At each baseline level, per 50 patients, control relapse counts across the four times are (3, 3, 1, 3) and treated counts are (2, 2, 7, 3). Both arms have two deaths at each time. Follow-up for survivors ends after all events. The first two times are days 7 and 14. Relapse differences through the second and third times are (4 − 6)/50 = −0.04 and (11 − 7)/50 = +0.08. The table has 2,000 rows, shuffled with seed 51219.

```python
# df is the fixed table above, with event times in seconds.
times = [604800, 1209600, 1209600 + gap, 2419200]
s = CausalStudy(df, design=TimeToEvent(time="t", event="j", treatment="a",
    baseline=("x",), grid="continuous", causes={1:"relapse", 2:"death"}))
q = RegimeContrast({"treated":1, "control":0}, reference="control", horizons=tuple(times[1:3]))
r = s.estimate(q, random_state=51219)
print(r.curve().parameter.nunique(), r["ate_regimen[treated vs control, relapse @ t=1.2096e+06]"].ci)
```

| Third event time after day 14 | Distinct curve keys of 12 | Day-14 difference | Pointwise 95% CI | Label | Warnings |
| --- | --- | --- | --- | --- | --- |
| 10 seconds (control) | 12 | −0.040607 | [−0.066871, −0.014343] | supported | none |
| 1 second | 6 | +0.079973 | [+0.046428, +0.113518] | supported | none |

Only the third event time and its corresponding query change. Both are strictly after day 14. The second fit assigns the later difference and interval to both times. A reader would infer increased relapse at day 14 where the same patients show a decrease. The default simultaneous brackets also exclude zero on opposite sides. This is a deterministic lookup check. It estimates no coverage probability. See [B5-201](B5.md#b5-201-two-distinct-event-times-can-return-the-same-supported-risk-and-interval) for the key construction, source references and suggested fix.
