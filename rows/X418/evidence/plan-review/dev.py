"""Development screen of the study's weakest-looking cells with its own seeds, before any confirmation draw. python dev.py SHARD SHARDS DRAWS"""
import sys,json,os; sys.path.insert(0,os.environ["PROBES"])
import confirm as Q
s,k,n=map(int,sys.argv[1:])
want=[(20,"ltmle_in_sample",20),(20,"ltmle_in_sample",30),(8,"ltmle_cross_fitted",30),(5,"ltmle_in_sample",30),(5,"ltmle_cross_fitted",20)]
cells=[c for c in Q.grid if (c[0],c[1],c[3]) in want]
j=0
for i in range(n):
    for c in cells:
        j+=1
        if j%k==s: print(json.dumps([c,i,Q.run(c,500000+i,False)],default=float),flush=True)
