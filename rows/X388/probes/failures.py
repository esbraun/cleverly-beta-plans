import re,csv,time
from pathlib import Path
start=time.process_time()
csv.field_size_limit(10000000)
for f in sorted(Path('tmle/tests/canonical').glob('*/**/*failures.csv')):
    with f.open(encoding='utf8') as stream:
        total=found=0
        for r in csv.DictReader(stream):
            total+=1
            if re.search(r'check_projection_rank|_UnidentifiedProjectionError|collinear across|reciprocal condition number|too far apart in validation fold|pre-node estimate of the features',str(r),re.I):
                found+=1
    if total: print(f.parent.name,f.name,total,found)
print('CPU',time.process_time()-start)
