"""Refit the groups that audit.py leaves out at its limit of 3 core-hours, in parts.

Run from the root of the library checkout, see README.md:
    open_groups.py list
    open_groups.py fit SET --part I --of N
    open_groups.py join SET --of N
It calls audit.py's own capture and `one`, so a key is refitted exactly as there. Only the limit is
gone and the keys are split: part I takes the keys whose position modulo N is I. Each part writes
its own checkpoint in ../scratch/open-groups and goes on from it. `join` writes the tables that
audit.py would have written, under the same names, once every key is there.
"""

import argparse
import hashlib
import json
import sys
import time
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "studies-build"))
import audit
from audit import a, band_rerun, cache, gates, out, pd, r, tab

#: A short name, the study, and one group of the set of keys that is fitted together.
SETS = {
    "ipsi-folds5": ("longitudinal-repeated-ipsi", "repeated_folds_5/ate_regimen[odds x0.5 vs natural course @ t=2]"),
    "ipsi-in-sample": ("longitudinal-repeated-ipsi", "interval_calibration/ipsi_0.5_vs_1.0_t2__in_sample"),
    "ipsi-crossfit": ("longitudinal-repeated-ipsi", "interval_calibration/ipsi_0.5_vs_1.0_t3__crossfit"),
    "sdr-mtp-up": ("longitudinal-sdr", "interval_calibration/mtp_up__correctly_specified"),
    "categorical-crossfit": ("stochastic-categorical-ltmle", "crossfit_overfitting/cross_fitted_policy_ltmle"),
    "mtp-crossfit": ("longitudinal-mtp", "crossfit_overfitting/cross_fitted_mtp_ltmle"),
    "mtp-n8000": ("longitudinal-mtp", "root_n_and_efficiency/up__n_8000"),
    # The sets of open-2.md.
    "cat-k3": (
        "long-horizon-categorical-ltmle",
        "categorical_k3/ate_regimen[mix vs low]",
    ),
    "cat-k4": (
        "long-horizon-categorical-ltmle",
        "categorical_k4/ate_regimen[mix vs low]",
    ),
    "cat-k5": (
        "long-horizon-categorical-ltmle",
        "categorical_k5/ate_regimen[mix vs low]",
    ),
    "cat-k5-mix": (
        "long-horizon-categorical-ltmle",
        "categorical_k5_mix/ate_regimen[mix vs low]",
    ),
    "cat-k5-crossfit": (
        "long-horizon-categorical-ltmle",
        "categorical_k5_crossfit/ate_regimen[mix vs low]",
    ),
    "bin-k3": (
        "long-horizon-ltmle",
        "binary_k3/ate_regimen[respond vs never]",
    ),
    "bin-k4": (
        "long-horizon-ltmle",
        "binary_k4/ate_regimen[respond vs never]",
    ),
    "bin-k5": (
        "long-horizon-ltmle",
        "binary_k5/ate_regimen[coin vs coinlast]",
    ),
    "sdr-binary-k4": (
        "long-horizon-sdr",
        "sdr_binary_k4/ate_regimen[coin vs never]",
    ),
    "sdr-binary-k5": (
        "long-horizon-sdr",
        "sdr_binary_k5/ate_regimen[coin vs never]",
    ),
    "sdr-categorical-k5": (
        "long-horizon-sdr",
        "sdr_categorical_k5/ate_regimen[mix vs low]",
    ),
    "sdr-categorical-k5-crossfit": (
        "long-horizon-sdr",
        "sdr_categorical_k5_crossfit/ate_regimen[mix vs low]",
    ),
    "sdr-categorical-k5-mix": (
        "long-horizon-sdr",
        "sdr_categorical_k5_mix/ate_regimen[mix vs low]",
    ),
    "sdr-policy-k5": (
        "long-horizon-sdr",
        "sdr_policy_k5/ate_regimen[mix vs low]",
    ),
    "sdr-policy-k5-mix": (
        "long-horizon-sdr",
        "sdr_policy_k5_mix/ate_regimen[mix vs low]",
    ),
    "dropout-folds1": (
        "longitudinal-incremental-dropout",
        "survival_folds_1/ate_regimen[odds x0.5 vs natural course @ t=2]",
    ),
    "dropout-folds5": (
        "longitudinal-incremental-dropout",
        "survival_folds_5/ate_regimen[odds x0.5 vs natural course @ t=2]",
    ),
    "dropout-competing": (
        "longitudinal-incremental-dropout",
        "interval_calibration/competing_contrast_x2_h3__correctly_specified",
    ),
    "dropout-survival": (
        "longitudinal-incremental-dropout",
        "interval_calibration/survival_contrast_x2_h3__correctly_specified",
    ),
    "bounds-boundaries-ltmle": (
        "mtp-boundaries",
        "boundaries_ltmle/ate_regimen[p1 vs natural]",
    ),
    "bounds-boundaries-sdr": (
        "mtp-boundaries",
        "boundaries_sdr/ate_regimen[p1 vs natural]",
    ),
    "bounds-atom-ltmle": (
        "mtp-boundaries",
        "atom_ltmle/ate_regimen[p5 vs natural]",
    ),
    "bounds-atom-sdr": (
        "mtp-boundaries",
        "atom_sdr/ate_regimen[p5 vs natural]",
    ),
    "bounds-p1-calibration": (
        "mtp-boundaries",
        "interval_calibration/p1__correctly_specified",
    ),
    "bounds-p2-calibration": (
        "mtp-boundaries",
        "interval_calibration/p2__correctly_specified",
    ),
    "bounds-p3-calibration": (
        "mtp-boundaries",
        "interval_calibration/p3__correctly_specified",
    ),
    "bounds-p4-calibration": (
        "mtp-boundaries",
        "interval_calibration/p4__correctly_specified",
    ),
    "bounds-p5-calibration": (
        "mtp-boundaries",
        "interval_calibration/p5__correctly_specified",
    ),
    "bounds-p4-sdr-calibration": (
        "mtp-boundaries",
        "interval_calibration/p4_sdr__correctly_specified",
    ),
    "bounds-p5-sdr-calibration": (
        "mtp-boundaries",
        "interval_calibration/p5_sdr__correctly_specified",
    ),
    "vector-mixed": (
        "vector-mtp",
        "longitudinal_vector_mixed/ate_regimen[dose up vs natural course]",
    ),
    "vector-calibration": (
        "vector-mtp",
        "interval_calibration/longitudinal_vector_density__correctly_specified",
    ),
    "vector-both-correct": (
        "vector-mtp",
        "double_robustness/longitudinal_vector_density__both_correct",
    ),
    "vector-outcome-correct": (
        "vector-mtp",
        "double_robustness/longitudinal_vector_density__outcome_correct",
    ),
    "vector-outcome-wrong": (
        "vector-mtp",
        "double_robustness/longitudinal_vector_density__outcome_wrong",
    ),
}


def find(label):
    """The job, the keys in audit.py's order, the group names of the file name, and the open ones."""
    slug, wanted = SETS[label]
    record = band_rerun.record_for(slug)
    names = set(tab[tab.study == slug].group)
    groups = {g.key: g for g in a._load(record).groups if g.key in names}
    phase = r.capture_primary if groups[wanted].kind == "truth" else r.capture_properties
    costs = pd.read_csv(out / f"cost-{slug}.csv").set_index("group")
    for job in phase(record):
        sets = defaultdict(list)
        for key in job.keys:
            subset = tuple(sorted(job.names_of(key) & groups.keys()))
            if subset:
                sets[subset].append(key)
        for subset, keys in sets.items():
            if wanted in subset:
                chosen = [
                    g
                    for g in subset
                    if costs.multiple[g] and costs.hours[g] > 3 and gates.loc[(slug, g), "refit"] != "none"
                ]
                stem = slug + "-" + hashlib.sha256(str(subset).encode()).hexdigest()[:10]
                return record, job, keys, subset, chosen, stem, groups, costs.hours[wanted]
    raise SystemExit(f"{label}: no keys")


def saved(path):
    done = {}
    if path.exists():
        with path.open("rb+") as f:
            while line := f.readline():
                if not line.endswith(b"\n"):
                    f.truncate(f.tell() - len(line))
                    break
                position, value = json.loads(line)
                done[position] = value
    return done


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("list", "fit", "join"))
    parser.add_argument("set", nargs="?", choices=SETS)
    parser.add_argument("--part", type=int, default=0)
    parser.add_argument("--of", type=int, default=1)
    parser.add_argument("--limit", type=int, help="stop after this many new keys, for a trial")
    args = parser.parse_args()
    folder = cache / "open-groups"
    folder.mkdir(parents=True, exist_ok=True)
    if args.mode == "list":
        for label in SETS:
            _, _, keys, subset, chosen, stem, _, hours = find(label)
            print(label, stem, len(keys), "keys", round(hours, 2), "core-hours")
            for g in chosen:
                print("   ", subset.index(g), g)
        return
    if args.set is None or not 0 <= args.part < args.of:
        raise SystemExit("Name a set, and a part from 0 to N-1")
    record, job, keys, subset, chosen, stem, groups, _ = find(args.set)
    paths = [folder / f"{stem}.{i}of{args.of}.jsonl" for i in range(args.of)]
    if args.mode == "fit":
        path, new = paths[args.part], 0
        done = saved(path)
        with path.open("a", newline="\n") as f:
            for position in range(args.part, len(keys), args.of):
                if position in done:
                    continue
                if args.limit is not None and new >= args.limit:
                    break
                start = time.process_time()
                value = audit.one(job, keys[position], set(chosen), record)
                if set(value) != set(chosen):
                    raise RuntimeError(f"key {position}: groups {set(chosen) - set(value)} absent")
                f.write(json.dumps([position, value], default=lambda x: x.item()) + "\n")
                f.flush()
                new += 1
                print(stem, position, round(time.process_time() - start, 2), flush=True)
        return
    done = {}
    for i, path in enumerate(paths):
        part = saved(path)
        if any(position % args.of != i for position in part):
            raise SystemExit(f"{path.name} holds keys of another part")
        done.update(part)
    missing = sorted(set(range(len(keys))) - done.keys())
    if missing or len(done) != len(keys):
        raise SystemExit(f"{len(missing)} keys missing, first {missing[:5]}")
    for name in chosen:
        df = pd.DataFrame([done[i][name] for i in range(len(keys))])
        if set(df.rep) != set(groups[name].rows.index) or not df.rep.is_unique:
            raise SystemExit(f"{name}: replicates differ from the committed rows")
        target = out / f"{stem}-{subset.index(name)}.parquet"
        df.assign(group=name, study=SETS[args.set][0]).to_parquet(target, index=False)
        print(target.name, len(df), hashlib.sha256(target.read_bytes()).hexdigest())


if __name__ == "__main__":
    main()
