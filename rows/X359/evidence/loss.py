import re,sys,numpy as np
cur=None;D={}
for l in open(sys.argv[1]):
    m=re.match(r"(\w+) (\w+) (\w+) (\d+) folds (\d)",l)
    if m: cur=m.groups();continue
    m=re.match(r"  (\w+)\s+cover ([\d. ]+)\|.*spread/tmle ([\d. ]+)\|",l)
    if m and cur: D[cur,m[1]]=(np.array(m[2].split(),float),np.array(m[3].split(),float))
for k in("cubic","linear","tree"):
    for n in("100","300","1000","4000"):
        for f in("1","5"):
            for a in("n",):
                L=[D[c,"tmle"][0]-D[c,a][0] for c,b in D if b==a and c[2]==k and c[3]==n and c[4]==f and c[0] not in("rsite","msite5")]
                if L: L=np.concatenate(L);S=np.concatenate([D[c,a][1] for c,b in D if b==a and c[2]==k and c[3]==n and c[4]==f and c[0] not in("rsite","msite5")]);C=np.concatenate([D[c,a][0] for c,b in D if b==a and c[2]==k and c[3]==n and c[4]==f and c[0] not in("rsite","msite5")]);print(k,n,"folds",f,a,f"cells {len(L)} loss mean {L.mean():.3f} worst {L.max():.3f} | spread {S.min():.2f}-{S.max():.2f} | cover {C.min():.3f}-{C.max():.3f}")
