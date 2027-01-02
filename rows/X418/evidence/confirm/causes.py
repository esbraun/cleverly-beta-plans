import pickle,json
from collections import Counter,defaultdict
T=pickle.load(open('causes.pkl','rb'))
R={tuple(r[0]):r for r in map(json.loads,open('report.jsonl')) if isinstance(r[0],list) and r[1]==20}
bad=0
for k,t in T.items():
    r=R[k]; u=sum(t['s'+b] for b in('20-30','30-40','40+')); h=sum(t['sh'+b] for b in('20-30','30-40','40+'))
    bad+= (r[2],r[3],r[4],r[5],r[6],r[7])!=(t['lost'],t['wh'],t['shown'],t['hit'],u,u-h)
print("mismatch with report",bad)
for b in('<20','20-30','30-40','40+'):
    n=sum(t['s'+b] for t in T.values()); h=sum(t['sh'+b] for t in T.values()); print("no other caution, eff",b,n,round(h/n,4))
for l in ('rel','keep'):
    for f in ('ltmle_in_sample','ltmle_cross_fitted'):
        n=sum(t[l] for k,t in T.items() if k[1]==f); h=sum(t[l+'h'] for k,t in T.items() if k[1]==f); print(l,f,n,round(h/max(n,1),4))
rel=[(round(t['relh']/t['rel'],3),t['rel'],k) for k,t in T.items() if t['rel']>=200]; rel.sort(key=lambda x:x[0]); print("released worst",rel[:8],len(rel))
g=defaultdict(Counter)
for k,t in T.items():
    if R[k][6]==0: g[(k[0],k[1][6:],)].update(t); g[(k[0],k[1][6:])]['targets']+=1
for k,t in sorted(g.items()):
    print(k,"targets",t['targets'],"req",t['req'],"lost",t['lost'],"withheld",t['wh'],"shown",t['shown'],"cov",round(t['hit']/max(1,t['shown']),3),"n>=20",t['n20'],{c[2:]:round(v/t['n20'],2) for c,v in t.most_common() if c.startswith('c:')},{c:v for c,v in t.most_common() if c.startswith('st:')})
print("without cause:",sum(1 for k,t in T.items() if R[k][6]==0 and t['n20']==0), [ (k,t['shown']) for k,t in T.items() if R[k][6]==0 and t['n20']==0][:20])
print("shown<1000 among notjudged",sum(1 for k,t in T.items() if R[k][6]==0 and t['shown']<1000))
print("--sparse")
g=defaultdict(Counter)
for k,t in T.items():
    if 0<R[k][6]<200: 
        t=Counter(t); t['u']=R[k][6]; t['m']=R[k][7]; t['targets']=1; g[(k[0],k[1][6:],k[4].split('t=')[-1] if 't=' in k[4] else '')].update(t)
for k,t in sorted(g.items()): print(k,"targets",t['targets'],"withheld",round(t['wh']/t['req'],2),"shown",t['shown'],"cov shown",round(t['hit']/t['shown'],3),"silent",t['u'],"misses",t['m'],{c[2:]:round(v/max(1,t['n20']),2) for c,v in t.most_common() if c.startswith('c:')})
