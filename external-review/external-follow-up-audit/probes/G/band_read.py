"""One law and one phase on committed records. No fitting and no pooling."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
import math
from pathlib import Path
import sys

from scipy.stats import beta, binom

from band_pilot_checks import plant_gate, screen
from band_records import REFS, encode, folder, inventory, load_record, metadata
from band_windows import check, phase_counts, read_lock, targets, windows


def interval(hits, n):
    check(0 <= hits <= n, "count")
    if n == 0:
        return dict(count=0, n=0, rate=None, mcse=None, exact99=None)
    p = hits/n
    lo = 0. if hits == 0 else float(beta.ppf(.005, hits, n-hits+1))
    hi = 1. if hits == n else float(beta.ppf(.995, hits+1, n-hits))
    return dict(count=hits, n=n, rate=p, mcse=math.sqrt(p*(1-p)/n), exact99=[lo, hi])


def classify(phase, hits, valid, endpoint, primary):
    total, _ = phase_counts(phase)
    p = REFS[endpoint]
    result = screen(hits, valid, total, p)
    record = dict(reference=p, n=valid, planned=total, alarm=None, trigger=None, tail=None)
    if phase == "confirmation":
        prior = primary["decisions"][endpoint]
        check(prior["trigger"] is True, "untriggered repeat")
        record.update(primary_alarm=prior["alarm"], primary_tail=prior["tail"])
    if result is None:
        return dict(record, disposition="unresolved")
    alarm, near = result
    tail = float(binom.sf(hits-1, total, p))
    if phase == "primary":
        label = (("alarm_pending" if alarm else "near_miss_pending") if near
                 else ("clear_alarm" if alarm else "no_alarm"))
    elif prior["alarm"]:
        label = "confirmed" if alarm else "discordant"
    else:
        label = "repeat_only" if alarm else "two_non_alarms"
    return dict(record, tail=tail, alarm=alarm, trigger=(phase == "primary" and near),
                disposition=label)


def self_tests():
    primary = dict(decisions={k: classify("primary", 89, 1250, k, None) for k in REFS})
    check(primary["decisions"]["nominal"]["trigger"]
          and not primary["decisions"]["gross"]["trigger"], "single endpoint lock")
    for prior_hits, states in ((89, ("discordant", "confirmed")),
                               (88, ("two_non_alarms", "repeat_only"))):
        primary["decisions"]["nominal"] = classify("primary", prior_hits, 1250, "nominal", None)
        for hits, label in zip((299, 300), states, strict=True):
            rec = classify("confirmation", hits, 5000, "nominal", primary)
            check(rec["disposition"] == label and rec["trigger"] is False, "no pooling")
    check(classify("confirmation", 300, 4999, "nominal", primary)["alarm"] is None
          and classify("primary", 160, 1249, "gross", None)["trigger"] is None, "incomplete")
    try:
        classify("confirmation", 568, 5000, "gross", primary)
    except ValueError:
        pass
    else:
        raise ValueError("untriggered reference accepted")
    check(interval(0, 100)["exact99"][0] == 0 and interval(100, 100)["exact99"][1] == 1,
          "all or no events")
    for sign in (1, -1):
        counts = Counter()
        accumulate(counts, dict(passed=True, mean=sign), "clean", sign)
        for passed, value in ((False, sign), (False, -sign), (True, sign)):
            accumulate(counts, dict(passed=passed, mean=value), "stale", sign)
        check(counts == dict(clean_valid=1, clean_rejected=0, stale_valid=3,
                             stale_rejected=2, signed=1, wrong_sign=1), "signed detection")
    for phase in ("primary", "confirmation"):
        n, paired = phase_counts(phase)
        for law in ("PJ1", "LJ1"):
            assigned = [i for a, b in windows(phase, law) for i in range(a, b)]
            check(assigned == list(range(n)) and sum(i < paired for i in assigned) == paired,
                  "packet coverage")


def verify_receipts(meta, observations):
    phase, cell = meta["phase"], meta["cell"]
    directory = folder(phase, cell)
    proof = {}
    for a, b in windows(phase, cell):
        digest = sha256()
        revisions = {}
        failures = 0
        for i in range(a, b):
            job, revision, checksum, failure = observations[i]
            check(revisions.setdefault(job, revision) == revision, "job changed revision")
            digest.update(encode([i, checksum]))
            failures += int(failure is not None)
        check(meta["origin"] in revisions.values(), "missing original release")
        verified = []
        for job, revision in revisions.items():
            env = Path("runs", "wave-" + job + ".txt").read_text().splitlines()
            check(env[0] == meta["pin"] + " " + revision, "wrong packet environment")
            logs = directory / job / "logs" / job
            name = f"{cell.lower()}-{a}"
            verify = logs / (name + "-verify.log")
            if not verify.exists():
                continue
            for suffix in ("", "-verify"):
                prefix = logs / (name + suffix)
                check(prefix.with_suffix(".status").read_text().strip() == "0"
                      and prefix.with_suffix(".stderr").is_file(), "packet status")
            report = json.loads(verify.read_text().splitlines()[-1])
            check(report == dict(verified=b-a, failures=failures, receipt=digest.hexdigest(),
                                 window=[a, b], revision=revision, origin=meta["origin"], job=job),
                  "packet verification hash")
            verified.append(report)
        check(len(verified) == 1, "need one successful verification per packet")
        proof[str(a)] = verified[0]
    return proof


def accumulate(counts, obs, label, sign):
    counts[label + "_valid"] += 1
    reject = obs["passed"] is False
    counts[label + "_rejected"] += int(reject)
    if label == "stale" and reject:
        counts["signed"] += int(obs["mean"]*sign > 0)
        counts["wrong_sign"] += int(obs["mean"]*sign < 0)


def summarize(meta, primary):
    phase, cell = meta["phase"], meta["cell"]
    n, planned = phase_counts(phase)
    files = inventory(meta)
    check(set(files) == set(range(n)), "missing, unexpected or skipped indices")
    counts, warnings, failures, descriptive = Counter(), Counter(), Counter(), Counter()
    by_support = defaultdict(Counter)
    receipts = {}
    errors = []
    sign = 1 if cell == "PJ1" else -1
    for i in range(n):
        row, done, checksum = load_record(meta, i, files[i])
        receipts[i] = row["job"], row["revision"], checksum, row["failure_at"]
        support = row["fit"].get("support", "unavailable")
        strata = by_support[support]
        strata["attempts"] += 1
        strata["paired"] += int(i < planned)
        if row["failure_at"] is not None:
            failures[row["failure_at"] + "/" + row["error"]["type"]] += 1
            errors.append(i)
        for category, message, count in row["fit"].get("warnings", []):
            warnings["original/" + category] += count
        for label, obs in row["calls"].items():
            for category, message, count in obs.get("refit_warnings", []):
                warnings[label + "/refits/" + category] += count
            for category, message, count in obs.get("warnings", []):
                warnings[label + "/public/" + category] += count
            if label in done:
                for tally in (counts, strata):
                    accumulate(tally, obs, label, sign)
            elif obs.get("verdict") == "descriptive":
                descriptive[label + "/" + support] += 1
    proof = verify_receipts(meta, receipts)
    clean, plant = counts["clean_valid"], counts["stale_valid"]
    gate = plant_gate(counts["signed"], plant, planned)
    decisions = {k: classify(phase, counts["clean_rejected"], clean, k, primary)
                 for k in targets(meta["stage_targets"])}
    return dict(**meta, no_pooling=True, attempts=n, planned_pairs=planned,
                eligible_clean=clean, eligible_plants=plant, receipts=proof,
                clean=interval(counts["clean_rejected"], clean),
                plant_rejections=interval(counts["stale_rejected"], plant),
                plant_signed=interval(counts["signed"], plant),
                wrong_sign=interval(counts["wrong_sign"], plant),
                plant_gate=gate, decisions=decisions, by_support=dict(by_support),
                descriptive=dict(descriptive), warnings=dict(warnings), errors=errors,
                failure_counts=dict(failures), missing_clean=n-clean, missing_plants=planned-plant,
                sensitivity_inconclusive=not gate,
                signal_with_weak_plant=not gate and any(d["alarm"] for d in decisions.values()))


def main(revision, phase, cell, origin, endpoints, lock="-"):
    self_tests()
    primary, checksum = read_lock(phase, cell, endpoints, lock)
    meta = metadata(revision, origin, phase, cell, endpoints, primary, checksum)
    result = summarize(meta, primary)
    result.update(read_revision=revision, read_checks=True)
    print(encode(result).decode(), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
