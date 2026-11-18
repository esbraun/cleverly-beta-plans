"""Run one replicate of set-A pilot labels with the checkout's code and print the rows, so the
rows at b053ebca and e3c42ffa can be compared bit for bit.  Usage: set_a_invariance.py LABEL..."""
import json, sys, warnings
warnings.simplefilter("ignore")
from tests.studies import mtp_density_tails_pilot as pilot
for label in sys.argv[1:]:
    for row in pilot._one(label, 0):
        keep = {k: row.get(k) for k in ("label", "reading", "estimate", "std_error", "covered", "ratio_error")}
        print(json.dumps(keep, default=float), flush=True)
