"""Observe calls to the public refit without altering the data, result, or draw."""
from unittest.mock import patch
import numpy as np
import pandas as pd
from cleverly import CausalStudy, RegimeContrast, TimeToEvent
from cleverly.survival import ContinuousSurvivalTMLE

seed, n = 51219, 400
rng = np.random.default_rng(seed)
first, second = [set(rng.choice(n, size=280, replace=False)) for _ in range(2)]
# A single early treated relapse. Place it in subset 1 but outside subset 2.
i = np.arange(n)
a = i % 2
event = np.select([i%10 < 4, i%10 < 8], [1,2], default=0)
t = np.where(event == 0, 5, np.where(i%10 < 2, 1, 3))
t[(i%10==4)|(i%10==5)] = 1
t[(a==1)&(event==1)] = 3
row = min(k for k in first-second if a[k]==1 and event[k]==1)
t[row] = 1
df = pd.DataFrame(dict(a=a,x=(i//10)%2,j=event,t=t))
study = CausalStudy(df, design=TimeToEvent(time="t",event="j",treatment="a",
                    baseline=("x",),grid="continuous",causes={1:"relapse",2:"death"}))
original = ContinuousSurvivalTMLE.refit

def counted(self, *args, **kwargs):
    calls.append(1)
    return original(self, *args, **kwargs)

print("only early treated relapse at row",row,"in subset 1, outside subset 2")
for h in [(2,4), (4,)]:
    q = RegimeContrast({"treated":1,"control":0}, reference="control",
                       horizons=h, restricted_horizons=(2,))
    r = study.estimate(q, random_state=seed, cross_fit=False, variance="influence_curve")
    calls = []
    with patch.object(ContinuousSurvivalTMLE,"refit",counted):
        try:
            print(r.diagnostics.refute(estimand="ate_regimen[treated vs control, relapse @ t=4]",
                    tests=("subset",), subset_fraction=.7, n_replicates=2,
                    random_state=seed).summary())
        except Exception as e:
            print(type(e).__name__, str(e))
    print("horizons",h,"restricted=(2,) refits",len(calls),"expected 0 before refusal")
