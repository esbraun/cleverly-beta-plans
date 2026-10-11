import sys, warnings, time
warnings.simplefilter("ignore")
import numpy as np
sys.path.insert(0, r"C:/Users/erics/Documents/Projects/cleverly-tmle-beta-x13")
from tests.studies import point_survival_properties as p
from tests.studies import point_survival_common as c
t0 = time.time()
truth = p.TRUTHS["survival_t5"][p.ESTIMAND["survival_t5"]]
scale = p.EFFICIENCY_SD["survival_t5"] / np.sqrt(2000)
for configuration in ("both_wrong", "outcome_correct", "mechanism_correct", "both_correct"):
    values = []
    for draw in range(8):
        frame = c.SURVIVAL.draw(8000, 990000 + draw)
        values.append(p.estimate_of(p.fit_label("survival_t5", frame, configuration=configuration), "survival_t5").psi)
    values = np.array(values)
    print(configuration, "standardized bias", round((values.mean() - truth) / scale, 3), "MC", round(values.std(ddof=1) / np.sqrt(8) / scale, 3), flush=True)
print("failure probe", p.failure_probe(20, n_jobs=4))
print("time", time.time() - t0)
