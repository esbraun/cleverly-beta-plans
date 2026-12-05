import sys, time
sys.path.insert(0, ".")
from tests.studies import inverse_weight_calibration_longitudinal_properties as P
t = time.time()
rows = P.generate_property_rows(n_jobs=2, budget=int(sys.argv[1]))
print("rows", rows.shape, "wall", round(time.time() - t, 1))
rec = P.fit_records(rows)
print(rec.groupby("group").seconds.agg(["mean", "max"]).round(2).to_string())
s = P.summarize_properties(rows)
print(s.to_string()[:4000])
