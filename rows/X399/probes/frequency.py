from collections import Counter
from time import process_time
from repro import fit, warnings, missingness_tilt

for j, p in enumerate((.8, .2, .1)):
    counts = Counter()
    start = process_time()
    for i in range(100):
        with warnings.catch_warnings(record=True) as seen:
            f = fit(1000 + 100*j + i, p, .15, 500)
            t = missingness_tilt(f, [-2., 2.]).to_frame()
        h = t[t.interval_status == "few_responders"]
        if len(h):
            counts["any"] += 1
            counts.update(zip(h.estimand, h.gamma))
            counts.update(set(w.category.__name__ for w in seen))
            if counts["any"] == 1:
                print(i, h.to_string(index=False))
        counts["fits"] += 1
    print(p, counts, round(process_time()-start, 2), flush=True)
