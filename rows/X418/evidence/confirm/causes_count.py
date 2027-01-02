import gzip,json,glob,pickle
from collections import Counter,defaultdict
from multiprocessing import Pool
def one(f):
    P={}
    for line in gzip.open(f,'rt'):
        (a,fa,z,j,l),i,xs=json.loads(line)
        for x in xs:
            t=P.setdefault((a,fa,j,l,x['name']),Counter()); t['req']+=1
            if 'lost' in x: t['lost']+=1; continue
            if x['hit'] is None: t['wh']+=1; t['st:'+x['status']]+=1; continue
            t['shown']+=1; t['hit']+=x['hit']
            e=x['eff']
            oth={c if w!="design degrees of freedom" else c+"_df" for c,w,_,_ in x['codes'] if not(c=="few_clusters" and w!="design degrees of freedom")}
            b='<20' if e<20 else '20-30' if e<30 else '30-40' if e<40 else '40+'
            # mutated: current floors
            old=any(c=="few_clusters" and w!="design degrees of freedom" for c,w,_,_ in x['codes'])
            if e>=20:
                t['n20']+=1; t['h20']+=x['hit']
                for c in oth: t['c:'+c]+=1
                t['oth:'+'+'.join(sorted(oth))]+=1
            if not oth:
                t['s'+b]+=1; t['sh'+b]+=x['hit']
                if e>=20 and old: t['rel']+=1; t['relh']+=x['hit']
                if e>=20 and not old: t['keep']+=1; t['keeph']+=x['hit']
    return P
if __name__=="__main__":
    T=defaultdict(Counter)
    with Pool(4) as p:
        for P in p.imap_unordered(one,glob.glob('parts/*.gz')):
            for k,v in P.items(): T[k].update(v)
    pickle.dump(dict(T),open('causes.pkl','wb')); print(len(T))
