"""The rule variants of rules.py on the plan's own laws. usage: loss.py <probes> <draws> <first seed> <out.csv> <route:law,...>
routes: laws (laws.py), pt (pt.py, kind/law), surv (surv.py), end (oth.py, kind/law), dose (routes.py)"""
import sys,warnings; warnings.simplefilter('ignore')
sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.abspath(__file__)))
import pandas as pd; from joblib import Parallel,delayed
def one(job,s,pr):
    warnings.simplefilter('ignore'); sys.argv[1]=pr; import rules,sim; k,l=job.split(':')
    try:
        if k=='laws': import laws; o=laws.law(l,s)
        elif k=='pt': import pt; o=[pt.one(*l.split('/'),s)]
        elif k=='surv': import surv; o=surv.one(l,s)
        elif k=='haz': import oth; o=oth.hazone(l,s)
        elif k=='end': import oth; o=oth.end(*l.split('/'),s)
    except Exception as e: o=[dict(err=repr(e)[:200])]
    return [dict(x,job=job,seed=s) for x in o]
if __name__=='__main__':
    import loss as X
    a=int(sys.argv[3]); t=pd.DataFrame(sum(Parallel(3)(delayed(X.one)(l,s,sys.argv[1]) for l in sys.argv[5].split(',') for s in range(a,a+int(sys.argv[2]))),[])); t.to_csv(sys.argv[4],index=False)
    if 'err' in t: print(t[t.err.notna()].groupby('job').err.value_counts().head(8).to_string()); t=t[t.err.isna()]
    t=t[t.shown.fillna(False).astype(bool)]; t['cov']=t['cov'].astype(float); q=lambda d:f"{len(d)}: {d['cov'].mean():.3f}" if len(d) else '0'
    for (l,c),d in t.groupby(['job','coef'],sort=False):
        b=d['c0.9']>.1; r=f"{l} [{c}] today {q(d)} | plan withholds {q(d[b])} keeps {q(d[~b])}"
        for m,n in((1,'gap'),(2,'gap .5'),(3,'.5 set'),(4,'.8 of top')):
            w=(d['c%g'%(m+.9)]>.1)&~b; r+=f" | {n}: +{q(d[w])}"
            if 'const' in d and d.const.notna().all(): r+=f" ({int((w&~d.const.astype(bool)).sum())} of {int((~d.const.astype(bool)).sum())} varying)"
        print(r)
