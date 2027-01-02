import gzip,json
from collections import defaultdict,Counter
from scipy.stats import beta
T=defaultdict(Counter); N=Counter(); last={}
for line in gzip.open('samples.jsonl.gz','rt'):
    r=json.loads(line); l=r['law']; assert r['i']==N[l]; N[l]+=1
    for k,e in r['body'].get('estimates',{}).items() if 'estimates' in r['body'] else []:
        t=T[l,k]
        if e is None or e.get('covered') is None: t['hidden']+=1; continue
        t['shown']+=1; t['unread']+=bool(e['unread']); c=e['covered']; t['cov']+=c
        f=any(m[0]=='poor_overlap' for m in e['marks']); assert f==e['fire']
        t['fire']+=f
        if t['all']<2000: t['all']+=1; t['allh']+=c
        if not f and t['s']<2000: t['s']+=1; t['h']+=c
        if not f: t['S']+=1; t['H']+=c
        if not e['marks']: t['clean']+=1; t['cleanh']+=c
SOUND="S1 S2 S4 S10 S13 M1 M2 normal200 normal1000 Z6 N5 N6 Y4 k1_l2_none_end k2_l2_none_end".split()
rep=json.loads(open('report.txt').read().split("\n",1)[1]); bad=0
for kind,v in rep.items():
    for l,x in v['laws'].items():
        assert x['draws']==N[l]
        for k,c in x['estimates'].items():
            t=T[l,k]; bad+=(c['shown'],c['silent'],c['hits'],c['fires'],c['unread'])!=(t['shown'],t['s'],t['h'],t['fire'],t['unread'])
print("sum",sum(N.values()),"estimates",len(T),"differences from report",bad)
fail=[]
for (l,k),t in T.items():
    n=N[l]; m=t['s']-t['h']; ok=(t['h']>=1766) if t['s']==2000 else m<=.04*n
    q=t['fire']/n
    if l!='F16' and (not ok or not t['shown'] or t['unread'] or (l in SOUND and q>.1)): fail.append((l,k))
    print(f"{l:15s} {k:30s} n {n:6d} hidden {t['hidden']:5d} fires {q:.3f} covers all {t['cov']/t['shown']:.3f} | silent {t['s']:5d} {t['h']/t['s'] if t['s'] else 0:.3f} misses/draws {m/n:.4f} | no caution at all {t['clean']:5d} {t['cleanh']/t['clean'] if t['clean'] else 0:.3f} | off {'passes' if t['allh']>=1766 else 'FAILS'}")
print("failed",fail)
for kind,v in rep.items():
    for l,x in v['laws'].items():
        for k,c in x['estimates'].items():
            t=T[l,k]; a=(c['shown'],c['silent'],c['hits'],c['fires'],c['unread']); b=(t['shown'],t['s'],t['h'],t['fire'],t['unread'])
            if a!=b: print("DIFF",l,k,a,b)
cl=[(t['cleanh']/t['clean'],t['clean'],l,k) for (l,k),t in T.items() if t['clean']>=200 and l!='F16']; cl.sort(); print("CLEAN lowest",cl[:5],len(cl),"pooled",sum(t['cleanh'] for (l,k),t in T.items() if l!='F16'),sum(t['clean'] for (l,k),t in T.items() if l!='F16'))
si=[(t['h']/t['s'],t['s'],l,k) for (l,k),t in T.items() if t['s']==2000 and l!='F16']; si.sort(); print("SILENT lowest full",si[:5],len(si))
print("quiet max",sorted([(t['fire']/N[l],l,k) for (l,k),t in T.items() if l in SOUND])[-3:])
