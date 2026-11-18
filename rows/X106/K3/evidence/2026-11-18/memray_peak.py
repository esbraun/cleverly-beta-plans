import sys, collections, memray
r = memray.FileReader(sys.argv[1]); depth=int(sys.argv[2])
agg = collections.Counter(); tot=0
for rec in r.get_high_watermark_allocation_records(merge_threads=True):
    st = rec.stack_trace(max_stacks=80); tot+=rec.size
    fr = [f for f in st if "cleverly/" in f[1] and "site-packages" not in f[1] and "rows/X106" not in f[1]]
    key = " <- ".join(f"{f[0]}:{f[1].split('cleverly/')[-1]}:{f[2]}" for f in fr[:depth]) if fr else "(outside cleverly)"
    agg[key] += rec.size
print("total at peak MiB", tot/2**20)
for k, v in agg.most_common(25):
    print(f"{v/2**20:8.1f}  {k}")
