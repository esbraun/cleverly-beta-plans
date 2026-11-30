"""CPU seconds per property fit on this container, by group, on the first keys of each group."""
import collections, time, warnings
warnings.simplefilter("ignore")
from tests.studies import mediation_static_properties as p
keys = p.payloads()
by = collections.defaultdict(list)
for k in keys:
    by[k[0][0]].append(k)
for g, ks in by.items():
    take = ks[:: max(1, len(ks) // 12)][:12]
    c = time.process_time()
    for k in take:
        p._replication(k, p._draw(k))
    per = (time.process_time() - c) / len(take)
    print(f"{g:11s} draws {len(ks):6d} cpu-s/fit {per:.3f} group CPU-h {per * len(ks) / 3600:.2f}")
