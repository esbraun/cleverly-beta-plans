import sys
from scipy.stats import binom
n = 3000
k = int(binom.ppf(.005,n,.90))-1
j = int(binom.ppf(.995,n,.90))+1
print(k,j,binom.cdf(k,n,.80),binom.sf(j-1,n,.95))
if len(sys.argv)>1:
    files = sys.argv[1:]
    assert len(files)==8
    results = []
    for shard,file in enumerate(files):
        lines = open(file).read().splitlines()
        assert lines[-1].startswith("end ") and not any(l.startswith("failed") for l in lines)
        own = [l.split() for l in lines if l[0].isdigit() and l.split()[1]=="3"]
        ix = [int(r[0]) for r in own]
        assert ix==sorted(set(ix)) and all(10000<=i<70000 and i%8==shard for i in ix)
        assert len(own)>=375
        results.extend(own[:375])
    hits = sum(int(r[5]) for r in results)
    print(hits,"below" if hits<=k else "above" if hits>=j else "inconclusive")
