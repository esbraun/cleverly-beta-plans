"""B5. Fixed finite law, ties, administrative censoring. Run python -B journey.py [n]."""
import sys
import numpy as np
import pandas as pd
from cleverly import CausalStudy, RegimeContrast, RegimeMean, TimeToEvent

SEED = 51219
ARMS = {"treated": 1, "control": 0}
CAUSES = {1: "relapse", 2: "death"}
DAYS = (7, 14, 21, 28)


def patients(n):
    assert n % 200 == 0
    a, x, i = np.indices((2, 2, n // 4)).reshape(3, -1)
    # Per 50 in each treatment x baseline cell. The control has twice
    # as many relapses as the treated at each time. Death is unaffected.
    i %= 50
    day = np.select([i < 6, i < 14, i < 22, i < 30], DAYS, default=35)
    order = i - np.select([i < 6, i < 14, i < 22, i < 30], [0, 6, 14, 22], default=30)
    event = np.where(i >= 30, 0, np.where(order < 4 - 2*a, 1, 2))
    # Keep death counts fixed by moving prevented relapses to administrative censoring.
    saved = (a == 1) & (order >= 2) & (order < 4) & (i < 30)
    frame = pd.DataFrame(dict(A=a, x=x, time=np.where(saved, 35, day),
                              event=np.where(saved, 0, event)), index=1000+3*np.arange(n))
    return frame.sample(frac=1, random_state=SEED)


def study(df, grid="continuous"):
    return CausalStudy(df, design=TimeToEvent(time="time", event="event", treatment="A",
                       baseline=("x",), grid=grid, causes=CAUSES))


def target(times, cut=()):
    return RegimeContrast(ARMS, reference="control", horizons=times, restricted_horizons=cut)


def adjacent(df):
    for shift in (1, 10):
        seconds = (604800, 1209600, 1209600+shift, 2419200)
        data = df.assign(time=df.time.replace(dict(zip((*DAYS, 35), (*seconds, 3024000)))))
        fit = study(data).estimate(target(seconds[1:3]), random_state=SEED,
                                   cross_fit=False, variance="influence_curve")
        print("spacing", shift, "expect treated relapse .08 then .12, control .16 then .24")
        print(fit.curve()[["estimand", "psi"]].to_string(index=False))
        print("day 14 treated", fit["cif_regimen[treated, relapse @ t=1.2096e+06]"].psi)


if __name__ == "__main__":
    adjacent(patients(int(sys.argv[1]) if len(sys.argv)>1 else 1000))
