"""X182 p16: per page row, codes at src refusal sites whose statement (strong) or function (weak) carries all row tokens."""
import csv, json, re, sys, collections
page = open(sys.argv[1]).read().split("\n")
rows = list(csv.DictReader(open(sys.argv[2])))
sites = [json.loads(l) for l in open(sys.argv[3])]
GENERIC = {"TMLE","LTMLE","CapabilityError","DataError","MethodConfigurationError","None","True","False"}
CODES = ("invalid_declaration","different_estimand","implementation_gap","inference_gap","api_redirection")
w = csv.writer(open(sys.argv[4], "w", newline=""))
w.writerow(["line","section","first_cell","stated","tokens","strong_codes","weak_codes","status","sites"])
n = collections.Counter()
for r in rows:
    first = page[int(r["line"])-1].strip().strip("|").split("|")[0]
    toks = [t for t in re.findall(r"`([^`]{2,60})`", first) if t not in GENERIC and t not in CODES]
    # keyword tokens 'x=' or 'x=...' -> also accept bare name
    keys = [re.split(r"[=(]", t)[0] or t for t in toks]
    stated = set(r["codes"].split(";"))
    strong, weak, where = set(), set(), []
    if keys:
        for s in sites:
            if all(k in s["stmt"] for k in keys): strong.add(s["code"]); where.append(f'{s["file"]}:{s["line"]}:{s["code"]}')
            elif all(k in s["fn"] for k in keys): weak.add(s["code"])
    if not keys: st = "no_tokens"
    elif strong & stated: st = "strong_pass"
    elif strong: st = "strong_other"
    elif weak & stated: st = "weak_pass"
    elif weak: st = "weak_other"
    else: st = "unmatched"
    n[st] += 1
    w.writerow([r["line"], r["section"], first[:110], ";".join(sorted(stated)), ";".join(keys), ";".join(sorted(strong)), ";".join(sorted(weak)), st, " ".join(where[:6])])
print(n)
