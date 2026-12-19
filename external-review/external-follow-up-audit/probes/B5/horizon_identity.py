"""A single fixed table. Move a tied failure time and its query by nine seconds."""
import warnings
import numpy as np
import pandas as pd
from cleverly import CausalStudy, RegimeContrast, TimeToEvent

seed = 51219
for gap in (10, 1):
    times = [604800, 1209600, 1209600 + gap, 2419200]
    rows = []
    for a, counts in enumerate(((3, 3, 1, 3), (2, 2, 7, 3))):
        # In every 50 patients per A and x, two deaths per time, remaining survivors
        # censored after the last event. No one leaves before either target time.
        for x in (0, 1):
            for t, count in zip(times, counts):
                rows += [(a, x, t, 1)] * count + [(a, x, t, 2)] * 2
            rows += [(a, x, 3024000, 0)] * (50 - sum(counts) - 8)
    df = pd.DataFrame(rows * 10, columns=["a", "x", "t", "j"]).sample(frac=1, random_state=seed)
    s = CausalStudy(df, design=TimeToEvent(time="t", event="j", treatment="a",
                    baseline=("x",), grid="continuous", causes={1:"relapse", 2:"death"}))
    q = RegimeContrast({"treated":1, "control":0}, reference="control", horizons=tuple(times[1:3]))
    print("gap", gap, "seconds. Expected relapse differences -0.04, +0.08 from counts.")
    with warnings.catch_warnings(record=True) as seen:
        warnings.simplefilter("always")
        r = s.estimate(q, random_state=seed)
        c = r.curve()
        print("distinct keys", c.parameter.nunique(), "expected 12 curve keys")
        print(c.loc[c.estimand.str.contains("relapse")].to_string(index=False))
        key = "ate_regimen[treated vs control, relapse @ t=1.2096e+06]"
        print("day 14", r[key].psi, r[key].ci, r[key].support.label)
    print("warnings", sorted(set(str(w.message) for w in seen))[:3])
