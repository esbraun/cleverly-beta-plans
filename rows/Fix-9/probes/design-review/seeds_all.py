"""Every declared seed of mtp-density-tails at full counts: distinct within the study, and
against every other registered study's primary replicate seeds at their full counts."""
from collections import Counter
from tests.studies import canonical_mtp_density_tails as study
from tests.studies import mtp_density_tails_properties as properties
from tests.studies import mtp_density_tails_pilot as pilot
from tests.studies.evidence.registry import registered
from tests.studies.evidence.seeds import replicate_seed, stream_seed

S = study.STUDY
named = []
for sc in study.SCENARIOS:
    named += [(("primary", sc, r), replicate_seed(S, sc, r)) for r in range(study.PRIMARY_REPLICATES)]
for family, stream, _c, _n, reps, _l in properties.FIT_SETS:
    if family == "cluster_warning":
        continue  # reads the ic_gap draws by design
    named += [(("property", family, stream, r), properties._seed(family, stream, r)) for r in range(reps)]
for label, (_k, _c, _n, draws) in pilot.PILOTS.items():
    reps = draws + (400 if label.startswith("calibration_") else 0)  # one extension in reserve
    named += [(("pilot", label, r), pilot.seed(label, r)) for r in range(reps)]
seeds = [s for _, s in named]
dup = [s for s, c in Counter(seeds).items() if c > 1]
print("study seeds:", len(seeds), "distinct:", len(set(seeds)), "duplicated values:", len(dup))
for s in dup:
    print("  collision", s, [k for k, v in named if v == s])
own = set(seeds)
foreign = {}
total = 0
for record in registered():
    if record.slug == S.slug:
        continue
    for sc in record.scenarios:
        for r in range(record.replicates):
            total += 1
            foreign.setdefault(replicate_seed(record, sc, r), []).append((record.slug, sc, r))
hits = own & set(foreign)
print("foreign primary seeds:", total, "shared with this study:", len(hits))
for s in sorted(hits)[:20]:
    print("  ", s, [k for k, v in named if v == s], foreign[s])
print("SEED used elsewhere:", any(r.seed == S.seed for r in registered() if r.slug != S.slug))
print("RESAMPLING_SEED used elsewhere:", any(r.resampling_seed == S.resampling_seed for r in registered() if r.slug != S.slug))
