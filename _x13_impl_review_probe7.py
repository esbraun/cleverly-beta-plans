import warnings
warnings.simplefilter("ignore")
import pandas as pd
import cleverly
assert "beta-x13" in cleverly.__file__
from cleverly import TimeToEvent
from cleverly.longitudinal import LongitudinalData
f = pd.DataFrame({"ftime": [1, 2, 3, 3, 1, 2, 3, 2, 1, 3] * 4, "ftype": [1, 0, 2, 0, 1, 1, 0, 2, 0, 1] * 4, "arm": [0, 1] * 20, "W": [0, 1, 1, 0, 1] * 8})
d = LongitudinalData.from_time_to_event(f, time="ftime", event="ftype", treatment="arm", baseline=["W"], grid=[1, 2, 3, 4])
print("container grid", d.time_grid, "labels", d.cause_labels)
for design in [TimeToEvent(time="ftime", event="ftype", treatment="arm", baseline=["W"]),
               TimeToEvent(time="ftime", event="ftype", treatment="arm", baseline=["W"], grid=[1, 2, 3, 4], causes={1: "relapse", 2: "death"})]:
    try:
        design.prepare(d)
        print("accepted", design.grid, design.causes)
    except Exception as e:
        print("refused", str(e)[:150])
