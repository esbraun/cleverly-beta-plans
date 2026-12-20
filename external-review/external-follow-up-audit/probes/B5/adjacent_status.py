"""B5-201. Same ordered event times, different spacing. Expected identical risks and intervals."""
from journey import patients, study, target, DAYS, SEED
import warnings

f = patients(2000)
for spacing in (10, 1):
    ts = (604800, 1209600, 1209600 + spacing, 2419200)
    df = f.assign(time=f.time.replace(dict(zip((*DAYS, 35), (*ts, 3024000)))))
    with warnings.catch_warnings(record=True) as log:
        warnings.simplefilter("always")
        r = study(df).estimate(target(ts[1:3]), cross_fit=False, random_state=SEED)
        rows = r.curve()
        print("spacing", spacing, "expected treated relapse .08 then .12, control .16 then .24")
        print(rows[["time","estimand","psi","ci_lower","ci_upper","support"]].to_string(index=False))
        first = r.curve(times=(ts[1],))
        print("first time only", first.loc[(first.arm=="treated") & (first.cause=="relapse"), "psi"].tolist())
        print("expected unique parameter keys 12 observed", rows.parameter.nunique())
        print("warnings", [str(w.message)[:160] for w in log])
