"""Independent tally of the two frozen correct-GLM decisions, without fits or draws."""
from collections import Counter
import gzip
from hashlib import sha256
import json
from math import isfinite, isqrt
from pathlib import Path

ROOT = Path("runs/R-sn-main")
LOG = ROOT / "logs/rmain-x165-glm-a"
PIN = "e42b72ba6b8aea7dde178f4c02ab8eb85654a62e"
WORKER = "cfe7b784d25767c2b1d0fadeb103c307d7453608"
DEPOSIT = "8930989cf6dc1cdca012b52daedde753d970ce64"
READ = "359d6c9c97d777b07c06fcb75c03dc2496f4d09c5714003bce5225ea449dc834"
ORDERED = "9f4318a02b54499bf97b8057b9abc37afff2e69073184ecbc131388390b0bb75"
CELLS = {"dense": (40, 73265000), "tail": (320, 73165000)}
TRUTH = {"blip[A1:1:intercept]": 2, "blip[A2:1:A1]": .7}
NAMES = set(TRUTH) | {"blip[A2:1:intercept]", "ate_regimen[a vs n]"}
SPLITS = {73166541: 0, 73170721: 0, 73167949: 4, 73173193: 4, 73180257: 2}


def require(ok, where):
    if not ok:
        raise ValueError(where)


def emit(event, **kw):
    print(json.dumps(dict(event=event, **kw), sort_keys=True, allow_nan=False))


def checked_bytes(path):
    require(path.is_file() and not path.is_symlink(), path)
    return path.read_bytes()


def logged(cell, low, high, stamp, verify):
    stem = LOG / (f"{cell}-{low}" + ("-verify" if verify else ""))
    require(checked_bytes(stem.with_suffix(".status")).strip() == b"0"
            and not checked_bytes(stem.with_suffix(".stderr")), stem)
    start, *items, end = map(json.loads, checked_bytes(stem.with_suffix(".log")).splitlines())
    require(start["stamp"] == stamp and start["event"] == "start"
            and (start["cell"], start["first"], start["end"]) == (cell, low, high)
            and end == dict(event="complete", cell=cell, first=low, end=high), stem)
    kind = "verify" if verify else "published"
    require(sorted(x["chunk"] for x in items) == list(range(low, high))
            and all(x["event"] == kind and x["attempts"] == 50 for x in items), stem)
    return {x["chunk"]: x["sha256"] for x in items}


def authenticate():
    readout = checked_bytes(ROOT / "read.jsonl")
    require(sha256(readout).hexdigest() == READ
            and checked_bytes(ROOT / "read.status").strip() == b"0"
            and not checked_bytes(ROOT / "read.stderr"), "readout")
    records = [json.loads(line) for line in readout.splitlines()]
    manifest = records[0]
    stamp = manifest["stamp"]
    require(manifest["deposit"] == DEPOSIT and stamp["plans"] == WORKER
            and stamp["library"] == PIN and manifest["ordered_digest"] == ORDERED, "stamp")
    root = ROOT / "main"
    require({p.name for p in root.iterdir()} == set(CELLS)
            and not any(p.is_symlink() or p.name.startswith(".pending-") for p in ROOT.rglob("*")),
            "directories")
    ledger = []
    for cell, (count, _) in CELLS.items():
        folder = root / cell
        require(sorted(p.name for p in folder.iterdir()) ==
                [f"{j:05d}.json.gz" for j in range(count)], cell)
        for low in range(0, count, 80):
            high = min(count, low + 80)
            published = logged(cell, low, high, stamp, False)
            require(published == logged(cell, low, high, stamp, True), (cell, low))
            for j in range(low, high):
                digest = sha256(checked_bytes(folder / f"{j:05d}.json.gz")).hexdigest()
                require(digest == published[j], (cell, j))
                ledger.append([cell, j, digest])
    require(len({h for _, _, h in ledger}) == 360
            and sha256(json.dumps(ledger, separators=(",", ":")).encode()).hexdigest() == ORDERED,
            "ordered compressed SHA256")
    return records, ledger


def validate(row, cell, seed):
    require((row["event"], row["cell"], row["seed"], row["fit_seed"]) ==
            ("attempt", cell, seed, seed + 1000000), seed)
    counts = row["counts"]
    a, b, c, d = counts
    require(sum(counts) == 2000 and c == row["k"] and c >= 6 and min(counts) > 0
            and 0 <= row["rare_W1"] <= c, seed)
    info = min(a*b/(a+b), c*d/(c+d), (a+b)*(c+d)/2000)
    require(info >= 5 and abs(info-row["info"]) < 1e-10, seed)
    train = row["training"]
    require(len(train) == 5 and all(len(t) == 4 and sum(t) == 1600 for t in train), seed)
    for k, n in enumerate(counts):
        require(sum(t[k] for t in train) == 4*n and all(0 <= t[k] <= n for t in train), seed)
    empty = [(j, k) for j, t in enumerate(train) for k, v in enumerate(t) if v == 0]
    require(row["warnings"] == row["messages"] == {}, seed)
    if empty:
        j = empty[0][0]
        require(cell == "tail" and empty == [(j, 2)] and c == 6
                and row["expected"] == "split" and row["refusal"] == "DataError"
                and "estimates" not in row and f"training rows of fold {j} " in row["message"]
                and "no row with A1 != 0 takes the level(s) 0" in row["message"], seed)
        return j
    require(row["expected"] == "return" and "refusal" not in row and row["folds_match"]
            and len(row["fitted_ratios"]) == 3
            and all(isfinite(x) and x >= .01 for x in row["fitted_ratios"])
            and set(row["estimates"]) == NAMES, seed)
    for estimate in row["estimates"].values():
        se, lo, hi = estimate["public"]
        point = estimate["psi"]
        require(estimate["issued"] is True and estimate["status"] == "influence_curve"
                and estimate["label"] == estimate["frame_support"] == "supported"
                and estimate["row"] == "G42.two_nodes" and "rate condition" in estimate["reason"]
                and estimate["scale"] == "skew_t" and estimate["df"] >= 5
                and estimate["plugin"] == estimate["public"]
                and estimate["frame"] == [point, se, lo, hi]
                and all(map(isfinite, [point, se, lo, hi, estimate["df"]]))
                and se > 0 and lo <= point <= hi and lo < hi, seed)
    return None


def cutoff(m):
    # At j the numerator of P(H <= j) is cdf, with denominator 20**m.
    denominator = 20**m
    cdf, mass = denominator, 19**m
    for j in range(m, 0, -1):
        if 5000*(cdf-mass) <= denominator < 5000*cdf:
            return j-1
        cdf -= mass
        mass, rem = divmod(mass*j, (m-j+1)*19)
        require(rem == 0, "binomial recurrence")
    raise ValueError("no cutoff")


def main():
    records, ledger = authenticate()
    stamp = records[0]["stamp"]
    split, returned, intervals = {}, Counter(), []
    for cell, j, digest in ledger:
        packet = checked_bytes(ROOT / "main" / cell / f"{j:05d}.json.gz")
        require(sha256(packet).hexdigest() == digest, (cell, j))
        data = json.loads(gzip.decompress(packet))
        require(data["meta"] == dict(stamp=stamp, cell=cell, chunk=j, start=50*j, stop=50*j+50)
                and len(data["rows"]) == 50, (cell, j))
        for i, row in enumerate(data["rows"]):
            seed = CELLS[cell][1]+50*j+i
            fold = validate(row, cell, seed)
            if fold is not None:
                split[seed] = fold
            else:
                returned[cell] += 1
                if cell == "tail":
                    intervals.append({key: row["estimates"][key]["public"][1:] for key in TRUTH})
    require(split == SPLITS and returned == {"dense": 2000, "tail": 15995}, "flow")
    m = len(intervals)
    require(m == returned["tail"] and m >= 1600, "denominator")
    h = cutoff(m)
    b = isqrt(19*m//400)
    complete = records[-1]
    require(complete["event"] == "complete" and complete["attempts"] == 18000
            and complete["controls_failed"] == complete["insufficient"] == []
            and complete["confirmation_review"] is None and complete["confirmation_authorized"] is False
            and set(complete["decisions"]) == set(complete["direct"]) == set(TRUTH), "completion")
    decisions = []
    for target, truth in TRUTH.items():
        hits = sum(pair[target][0] <= truth <= pair[target][1] for pair in intervals)
        near = abs(hits-h) <= b
        direct = hits < h-b
        result, = (r for r in records if r["event"] == "performance" and r["cell"] == "tail"
                   and r["target"] == target and r["primary_subset"] == "supported_issued")
        original = complete["decisions"][target]
        require(result["primary_decision"] == original and result["coverage"]["k"] == hits
                and result["coverage"]["n"] == result["m"] == m and result["controls_pass"]
                and original["h"] == h and original["signal"] == direct and direct
                and original["near"] == original["request_reviewed_4R"] == near
                and not original["review_hold"], target)
        decisions.append(dict(target=target, truth=truth, m=m, hits=hits, h=h, b=b,
                              near=near, direct=direct))
    emit("inventory", ordered_digest=ORDERED, read_sha256=READ, chunks=len(ledger),
         returned=returned, refused_folds=split, warnings=0)
    for decision in decisions:
        emit("decision", **decision)
    emit("complete", attempts=18000, decisions=len(decisions), agreement=True)


if __name__ == "__main__":
    main()
