"""The verdict of a sampled gate when any k of its committed draws are left out.

For a clause that reads the errors and standard errors of one cell, the removed sets that are
extreme for it have a sorted form. Each set below is removed and the study's own clause reads the
rest, with its own seed and its own interval (its `candidates` at no lost draw).
"""
import dataclasses, math
import numpy as np, pandas as pd
from tests.studies.evidence import property_failures as pf
from tests.studies.evidence.inference import student_interval

def cut(order, k): return np.sort(order[:k])

def var_window(e, k):
    """Kept window of least variance: exact, since the least-variance subset is contiguous."""
    o=np.argsort(e,kind='stable'); x=e[o]-e.mean(); n=len(x); m=n-k
    a=np.r_[0,np.cumsum(x)]; b=np.r_[0,np.cumsum(x*x)]
    v=(b[m:]-b[:n-m+1])/m-((a[m:]-a[:n-m+1])/m)**2
    i=int(np.argmin(v)); return np.r_[o[:i],o[i+m:]]

def blocks(e, k, c, sign):
    """Removed block that is worst for sign*mean + c*sd/sqrt(m), c>0. Exact: the end is convex in
    each kept value, so no kept value lies between two removed ones."""
    o=np.argsort(e,kind='stable'); x=e[o]-e.mean(); n=len(x); m=n-k
    a=np.r_[0,np.cumsum(x)]; b=np.r_[0,np.cumsum(x*x)]
    s=a[-1]-(a[k:]-a[:n-k+1]); q=b[-1]-(b[k:]-b[:n-k+1])
    sd=np.sqrt(np.maximum(q-s*s/m,0)/(m-1))
    i=int(np.argmax(sign*s/m+c*sd/math.sqrt(m))); return o[i:i+k]

def ratio(e, se, k, sign, rms=False):
    """Removed set for the largest (sign 1) or least (-1) mean(se)/sd(e), and if it is a fixed point.

    With mean mu, sd v**.5 and mean SE S held, the set is the k least scores
    sign*(se/S - m/(m-1)*(e-mu)**2/(2v)). Least ratio: a set that solves its own scores is the
    global optimum, because sd <= (v + sum((e-mu)**2)/(m-1))/(2*v**.5) for every mu and v.
    With rms the numerator is the root mean square of se, and the same holds for its square.
    Largest ratio: the optimum solves its own scores, and a grid of (mu, v) starts looks for it.
    """
    if rms: se=se*se
    n=len(e); m=n-k; w2=1. if rms else 2.; best=(-math.inf,None,False); M=e.mean(); D=e.std(ddof=1); A=se.mean()
    lo=e[np.setdiff1d(np.arange(n),var_window(e,k))].std(ddof=1)/D
    starts=[(M,D*D,A)]
    if sign>0:
        starts=[(M+a*D,(b*D)**2,A) for a in np.linspace(-.5,.5,9) for b in np.linspace(.95*lo,1.05,5)]
    else:
        w=blocks(e,k,1e6,1); q=np.setdiff1d(np.arange(n),w); starts.append((e[q].mean(),e[q].var(ddof=1),se[q].mean()))
    done={}
    for mu,v,S in starts:
        last=None
        for _ in range(100):
            t=sign*(se/S-m/(m-1)*(e-mu)**2/(w2*v)); r=np.sort(np.argsort(t,kind='stable')[:k]); key=r.tobytes()
            if key in done: break
            keep=np.ones(n,bool); keep[r]=False
            mu=e[keep].mean(); v=e[keep].var(ddof=1); S=se[keep].mean(); done[key]=1
            t=sign*(se/S-m/(m-1)*(e-mu)**2/(w2*v))
            fixed=t[r].max()<=t[keep].min()+1e-12
            val=sign*(math.sqrt(S) if rms else S)/math.sqrt(v)
            if val>best[0]: best=(val,r,fixed)
    return best[1],best[2]

def bound(e, se, k, sign):
    """Outer bound of the ratio: the two parts at their own extremes."""
    keep=np.ones(len(e),bool); keep[var_window(e,k) if sign>0 else blocks(e,k,1e6,1)]=False
    s=np.sort(se); return (s[k:] if sign>0 else s[:len(s)-k]).mean()/e[keep].std(ddof=1)

def removals(e, se, k, level=.99):
    from scipy.stats import t
    c=t.ppf((1+level)/2,len(e)-k-1)
    out={'mean up':blocks(e,k,c,1),'mean down':blocks(e,k,c,-1),
         'sd least':var_window(e,k),'sd most':blocks(e,k,1e6,1)}
    if np.isfinite(se).all():
        out|={'ratio up':ratio(e,se,k,1)[0],'ratio down':ratio(e,se,k,-1)[0]}
    return out

SETS={'S1':('mean up','mean down'),'S4':('ratio up','ratio down'),'S5':('ratio up','ratio down')}

def omit(record, module, group, summary, row, k):
    """True, False or None (not covered) for each clause of one property gate, k draws left out."""
    rule=pf.rule_for(row['property'],module)
    if rule is None: return None
    truth=pf.Context(record,group,summary,{},pf.module_groups(module))
    out={}
    row=row.copy(); row['failed_replicates']=0
    e=pf._errors(truth,group); se=group['std_error'].to_numpy(float); y=group['covered'].to_numpy(float)
    sets=None
    for c in rule.clauses:
        if not c.applies(truth,row): continue
        if c.reads or c.candidates is None: out[c.name]=(c.statistic,None); continue
        if c.statistic in ('S2','S3'):
            z=y if c.statistic=='S2' else group['rejected'].to_numpy(float)
            use=[np.argsort(z,kind='stable')[:k],np.argsort(-z,kind='stable')[:k]]
        elif c.statistic in SETS:
            if not np.isfinite(e).all() or (c.statistic!='S1' and not np.isfinite(se).all()):
                out[c.name]=(c.statistic,None); continue
            sets=sets or removals(e,se,k,record.margins.confidence_level)
            use=[sets[s] for s in SETS[c.statistic]]
        else: out[c.name]=(c.statistic,None); continue
        base=all(j.passed for _,j in c.candidates(truth,row))
        ok=base; low=math.inf
        for r in use:
            keep=np.ones(len(group),bool); keep[r]=False
            ctx=dataclasses.replace(truth,rows=group.loc[keep])
            vs=[j for _,j in c.candidates(ctx,row)]
            ok&=all(j.passed for j in vs); low=min(low,*(j.slack for j in vs))
        out[c.name]=(c.statistic,ok,base,c.read(truth,row).passed)
    return out

def linked(record, module, rows, summary, row, share):
    """The clauses that read more than one cell: a displacement of paired arms (S12) and a rate
    over a ladder of sizes (S6). `share` is the upper limit of the share of lost draws."""
    rule=pf.rule_for(row['property'],module); ctx=pf.Context(record,rows,summary,{},pf.module_groups(module)); out={}
    for c in rule.clauses:
        if not c.applies(ctx,row) or not c.reads or c.statistic not in ('S12','S6'): continue
        cells=list(dict.fromkeys(c.reads(ctx,row))); frames={q:ctx.cell(*q) for q in cells}
        cut=lambda x,r: x[~np.isin(np.arange(len(x)),r)]
        if c.statistic=='S12':
            base=[j for _,j in c.candidates(ctx,row)][0]; least=math.inf; threshold=float(row_value(row,c,ctx))-c.read(ctx,row).slack
            for a,b in zip(cells[::2],cells[1::2]):
                p,q=(frames[z].sort_values('replicate') for z in (a,b))
                if list(p.replicate)!=list(q.replicate): least=None; break
                k=math.ceil(share*len(p)); u=pf._errors(ctx,p); d=np.sort(pf._errors(ctx,q)-u)
                lo,hi=d[:len(d)-k].mean(),d[k:].mean(); sd=np.delete(u,blocks(u,k,1e6,1)).std(ddof=1)
                least=min(least,0. if lo<=0<=hi else min(abs(lo),abs(hi))/sd)
            out[c.name]=(c.statistic,None if least is None else bool(least>=threshold),base.passed,c.read(ctx,row).passed)
        else:
            sizes={q:float(frames[q].n.iloc[0]) for q in cells}; mid=np.mean(np.log(list(sizes.values()))); oks=[]
            for flip in (1,-1):
                for stat in ('spread','reported'):
                    parts=[]
                    for q in cells:
                        x=frames[q]; e=pf._errors(ctx,x); se=x.std_error.to_numpy(float); k=math.ceil(share*len(x))
                        big=flip*(math.log(sizes[q])-mid)>0
                        r=(blocks(e,k,1e6,1) if big else var_window(e,k)) if stat=='spread' else np.argsort(se if big else -se,kind='stable')[:k]
                        parts.append(cut(x,r))
                    red=dataclasses.replace(ctx,rows=pd.concat(parts,ignore_index=True))
                    oks+=[j.passed for _,j in c.candidates(red,row)]
            out[c.name]=(c.statistic,all(oks),all(j.passed for _,j in c.candidates(ctx,row)),c.read(ctx,row).passed)
    return out

def row_value(row, c, ctx):
    m=c.read(ctx,row).slack
    for name in row.index:
        if 'displacement' in str(name):
            v=row[name]
            if isinstance(v,(float,np.floating)) and np.isfinite(v): return v
    raise ValueError('no displacement column')
