import gzip,json,glob
from collections import Counter,defaultdict
from multiprocessing import Pool
def one(f):
    P={}
    for line in gzip.open(f,'rt'):
        (a,fa,z,j,l),i,xs=json.loads(line)
        if fa!="ltmle_in_sample": continue
        for x in xs:
            if x.get('hit') is None: continue
            t=P.setdefault((a,j,l,x['name']),Counter())
            oth={c for c,w,_,_ in x['codes'] if not(c=="few_clusters" and w!="design degrees of freedom")}
            if oth<={"same_rows"}:
                for k in (20,30,40):
                    if x['eff']>=k: t[k]+=1; t[-k]+=1-x['hit']
                if x['eff']<20: t['lo']+=1; t['lom']+=1-x['hit']
    return P
if __name__=="__main__":

    from scipy.stats import beta
    gate=lambda n,m: m<=min(80,16+n//10) or beta.ppf(.05,n-m,m+1)>=.87
    T=defaultdict(Counter)
    with Pool(4) as p:
        for P in p.imap_unordered(one,glob.glob('parts/*.gz')):
            for k,v in P.items(): T[k].update(v)
    for k in (20,30,40):
        q=[(1-t[-k]/t[k],t[k],key) for key,t in T.items() if t[k]]
        print(k,"targets",len(q),"rows",sum(t[k] for t in T.values()),"cov",round(1-sum(t[-k] for t in T.values())/sum(t[k] for t in T.values()),4),"fail",[ (key,t[k],t[-k]) for key,t in T.items() if t[k] and not gate(t[k],t[-k])])
        q=sorted([x for x in q if x[1]>=200],key=lambda x:x[0]); print(len(q),[(round(a,3),n,key) for a,n,key in q[:8]])
    print("below 20",sum(t['lo'] for t in T.values()),1-sum(t['lom'] for t in T.values())/sum(t['lo'] for t in T.values()))
    d=defaultdict(Counter)
    for (a,j,l,n),t in T.items(): d[a].update(t)
    print({a:(t[20],round(1-t[-20]/t[20],3)) for a,t in d.items() if t[20]})
    import pickle
    A=pickle.load(open('causes.pkl','rb'))
    un=[k for k in A if (k[1]=="ltmle_in_sample" and not T.get((k[0],k[2],k[3],k[4]),{}).get(20)) or (k[1]!="ltmle_in_sample" and not sum(A[k]['s'+b] for b in('20-30','30-40','40+')))]
    print("no reading even so",len(un),Counter((k[0],k[1]) for k in un),Counter(k[4] for k in un))
