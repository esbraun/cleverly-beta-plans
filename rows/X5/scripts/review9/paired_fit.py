"""Review 9: fresh paired fits of law S, spline h/r ("study") against correctly specified h/r
("param", calib_correct_hr.TrueLogit), on the same draws and fit seeds, to read the paired
difference of the SE ratio and coverage between the arms (plan rev 8.1, 5.1 "Why the spline h/r
cannot be the gated arm").

Usage: PYTHONPATH=/home/user/x5r9:../plan:../route python paired_fit.py OUT N R START JOBS STREAM
Reuses route_fit.one (cleverly-tmle 3dbe7311b). Streams are review-only and disjoint from every
plan stream: "x5r9-paired-n8000", "x5r9-paired-n2000"."""
import json
import sys
from multiprocessing import Pool

import route_fit

if __name__ == "__main__":
    path, n, R, start, jobs, stream = sys.argv[1:7]
    n, R, start, jobs = int(n), int(R), int(start), int(jobs)
    with Pool(jobs) as p, open(path, "a") as h:
        for rec in p.imap_unordered(route_fit.one, [("S", r, n, stream) for r in range(start, start + R)],
                                    chunksize=2):
            h.write(json.dumps(rec) + "\n")
            h.flush()
