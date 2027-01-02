from tests.studies import x428 as m
from pathlib import Path
from unittest.mock import patch
import csv,sys
o=Path(sys.argv[1])
for j in range(15):
    for b in range(40):
        p=o/str(1+b%8)
        p.mkdir(parents=True,exist_ok=True)
        with (p/f"{j}-{b}.csv").open("w") as f:
            writer=csv.writer(f)
            for i in range(b*100,b*100+100):
                for key in ("par","paf"):
                    hit=i<((2774 if j in (4,10) else 3724)-int(j>=7))
                    writer.writerow([j,i,key,0,1,-1 if hit else .1,1,0,int(hit),1,1+int(i>=2974),0,"unavailable","",1,int(j==13)])
with patch.object(m,"declared",lambda path:path):
    m.merge(o)
print("Synthetic merge passed")
