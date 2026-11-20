"""Rev 11c: replace only the continuous families' entries of constants.json from a fit.py output.
Usage: merge11c.py FIT.json"""
import json, sys
fit = json.load(open(sys.argv[1])); cur = json.load(open("constants.json"))
for fam in ("ltmle_continuous", "sdr_continuous"):
    cur[fam] = fit[fam]
json.dump(cur, open("constants.json", "w"), indent=1, sort_keys=True)
