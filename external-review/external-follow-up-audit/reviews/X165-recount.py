"""Read-only X165 tail recount, plans fd9fa9880b01805036c81e62356667c9dbd94f51.
Use from the audit directory. No draws, library imports or original reader.
"""
import gzip
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
from statistics import fmean, stdev

# SHA256 of ordered [cell,index,compressed SHA256] manifests at the above SHA.
STAGES = (
    ("x165", 30700000, 4000, {30700406: 4, 30701372: 4},
     "89e12e53d3abb79a8ae1d79d8271e8552b6fa438",
     "7b11ff9e096c27f9643eb8bfc2ed96bbf468146bebc098d9a752702dea620c45"),
    ("confirm165", 35700000, 16000, {35702990: 2, 35709027: 1, 35711726: 2},
     "1f4ad3f3cf4fc13549efded593f5366716e54e74",
     "1815fddd68dcae5e5e57be1c53051d160858f07d61f1208a4583608624e5df8a"),
)
TARGETS = {"blip[A1:1:intercept]": 2.0, "blip[A2:1:A1]": .7}
NAMES = set(TARGETS) | {"blip[A2:1:intercept]", "ate_regimen[a vs n]"}


def check(condition, context):
    if not condition:
        raise ValueError(context)


def collect(stage, base, n, folds, worker, digest):
    root = Path("runs/R-long-" + stage) / "main"
    sizes = {"tail": n // 50}
    if stage == "x165":
        sizes = {"weak": 4, "tail": 80, "milder": 80, "dense": 40}
    check(set(root.iterdir()) == {root / key for key in sizes}, root)
    manifest, chunks = [], []
    for key, count in sizes.items():
        files = sorted((root / key).iterdir())
        check([f.name for f in files] == [f"{i:05d}.json.gz" for i in range(count)], key)
        for i, path in enumerate(files):
            block = path.read_bytes()
            manifest.append([key, i, sha256(block).hexdigest()])
            if key == "tail":
                chunks.append(block)
    encoded = json.dumps(manifest, separators=(",", ":")).encode()
    check(sha256(encoded).hexdigest() == digest, stage)
    issued, refused = [], {}
    six = 0
    for j, block in enumerate(chunks):
        doc = json.loads(gzip.decompress(block))
        meta = doc["meta"]
        check(meta["plans"] == worker and meta["cell"] == "tail" and meta["chunk"] == j
              and meta["library"] == "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
              and meta["base"] == base and meta["R"] == n and len(doc["rows"]) == 50, j)
        for i, row in enumerate(doc["rows"]):
            seed = base + j * 50 + i
            check(row["seed"] == seed and row["fit_seed"] == seed + 1000000
                  and row["kind"] == "attempt" and row["case"] == "tail"
                  and row["n"] == 2000 and row["row"] == "X165", seed)
            a, b, c, d = row["counts"]
            check(a+b+c+d == 2000 and min(a,b,c,d) > 0 and c == row["k"] and c >= 6, seed)
            six += c == 6
            info = min(a*b/(a+b), c*d/(c+d), (a+b)*(c+d)/2000)
            check(info >= 5 and abs(info-row["information"]) < 1e-12, seed)
            check(row["warnings"] == row["messages"] == {}, seed)
            if "refusal" in row:
                msg = row["message"]
                check(row["refusal"] == "DataError" and "estimates" not in row
                      and msg.startswith(f"the training rows of fold {folds[seed]} ")
                      and "cannot identify the blip at node 2 (A2)" in msg
                      and "no row with A1 != 0 takes the level(s) 0" in msg, seed)
                refused[seed] = dict(counts=row["counts"], info=info, message=msg)
                continue
            returns = row["estimates"]
            check(set(returns) == NAMES, seed)
            for e in returns.values():
                check(e["issued"] is True and e["label"] == "supported"
                      and e["status"] == "influence_curve" and e["scale"] == "skew_t"
                      and e["row"] == "G42.two_nodes" and e["row"] in e["reason"], seed)
            issued.append(returns)
    check(set(refused) == set(folds) and len(issued) + len(refused) == n, stage)
    check(six == (3432 if stage == "x165" else 13628), stage)
    print(json.dumps(dict(stage=stage, authenticated=digest, attempts=n, six=six,
                          refused=refused, all_supported_issued=len(issued), warnings=0)))
    return stage, issued


def cutoff(m):
    # Binomial(m,19/20) mass at j has numerator choose(m,j)*19**j over 20**m.
    bound = 20**m // 5000
    term, cumulative = 1, 0
    for j in range(m+1):
        cumulative += term
        if cumulative > bound:
            return j-1
        term = term * (m-j) * 19 // (j+1)
    raise ArithmeticError(m)


def recount(stage, issued):
    m = len(issued)
    check(m >= 500, stage)
    h = cutoff(m)
    for name, truth in TARGETS.items():
        errors, scales = [], []
        hits = half = 0
        for result in issued:
            e = result[name]
            se, lo, hi = e["plugin"]
            psi = e["psi"]
            check(0 < se < float("inf") and float("-inf") < lo <= psi <= hi < float("inf")
                  and lo < hi, name)
            errors.append(psi-truth)
            scales.append(se)
            hits += lo <= truth <= hi
            half += (psi+lo)/2 <= truth <= (psi+hi)/2
        q, sd = hits/m, stdev(errors)
        ratio, bias = fmean(scales)/sd, fmean(errors)
        shift = sd / 2
        rmse = sqrt(fmean(x*x for x in errors))
        shifted = sqrt(fmean((x+shift)**2 for x in errors))
        print(json.dumps(dict(stage=stage, target=name, m=m, hits=hits, q=q,
                              mcse=sqrt(q*(1-q)/m), h=h, signal=hits <= h,
                              near=400*(hits-h)**2 <= 19*m, mean_se=fmean(scales),
                              sd=sd, bias=bias, bias_mcse=sd/sqrt(m), se_ratio=ratio,
                              half_hits=half, half_ratio=ratio/2, shifted_z=(bias+shift)/sd,
                              rmse=rmse, shifted_rmse=shifted), allow_nan=False))


if __name__ == "__main__":
    deposits = [collect(*args) for args in STAGES]
    for deposit in deposits:
        recount(*deposit)
    print(json.dumps({"event": "complete", "pooled": False}))
