import statistics,json,os,math,sys,collections
P='/tmp/x337p/'
SRC=[('reach/','x'),('probe/','o'),('probe2/','o'),('tail/','t'),('probe25/','o')]+[('t25-'+s+'/','y') for s in ('ep-crr','ep-outcome-types','mtp-policy-variance','two-phase-tmle')]+[('wide/','x'),('ref/','r')]
ID={"property","cell","scenario","estimand","replicate","role"}
num=lambda v: float(v) if isinstance(v,(int,float)) else math.nan
def files(s):
    out={}
    for d,k in SRC:
        hd=P+('probe2/' if d=='tail/' else 'probe25/' if k=='y' else d)+'head/'+s; bd=P+d+'base/'+s
        if not(os.path.isdir(hd) and os.path.isdir(bd)): continue
        for f in set(os.listdir(hd))&set(os.listdir(bd)):
            if f[0].isdigit() and f.endswith('.json'):
                if f not in out or (out[f][2]=='x' and k!='x') or k=='r': out[f]=(hd+'/'+f,bd+'/'+f,'x' if k=='x' else 'o')
    return out
def one(s):
    r=dict(study=s,draws=0,ord=0,moved=0,moved_ord=0,rows=0,rmv=0,maxz=0.,flips=0,shown=0,withheld=0,maxser=0.); C=collections.defaultdict(lambda:[0,0.,0.,0.,0,0,0,0.])
    F=files(s)
    D={f:(json.load(open(h)),json.load(open(b)),k) for f,(h,b,k) in F.items()}
    nm=lambda x:f"{x.get('property') or x.get('scenario')}/{x.get('cell') or x.get('estimand')}/{x.get('estimand') or ''}/{x.get('implementation') or ''}"
    M=collections.defaultdict(list)
    for _,b,_k in D.values():
        for y in b['rows']:
            v=num(y.get('std_error')); v>0 and M[nm(y)].append(v)
    M={c:statistics.median(v) for c,v in M.items()}
    for f,(h,b,k) in D.items():
        r['draws']+=1; r['ord']+=k=='o'; mv=0
        if h['error']!=b['error']: r['withheld']+=1; mv=1
        for x,y in zip(h['rows'],b['rows']):
            c=f"{x.get('property') or x.get('scenario')}/{x.get('cell') or x.get('estimand')}/{x.get('estimand') or ''}/{x.get('implementation') or ''}"
            e0,e1,s0,s1=(num(y.get('estimate')),num(x.get('estimate')),num(y.get('std_error')),num(x.get('std_error')))
            r['rows']+=1; z=abs(e1-e0)/M[c] if c in M else math.nan
            d={q for q in set(x)&set(y)-ID if 'seconds' not in q and x[q]!=y[q] and not(isinstance(x[q],float) and isinstance(y[q],float) and (math.isnan(x[q]) and math.isnan(y[q]) or abs(x[q]-y[q])<=1e-9*max(1,abs(y[q]))))}
            if d: mv=1; r['rmv']+=1
            if z==z and d: r['maxz']=max(r['maxz'],z)
            if s0>0 and s1>0 and d: r['maxser']=max(r['maxser'],abs(s1/s0-1))
            fl=x.get('covered')!=y.get('covered') and not(num(x.get('covered'))!=num(x.get('covered')) and num(y.get('covered'))!=num(y.get('covered'))); r['flips']+=fl
            if s0==s0 and s1!=s1: r['withheld']+=1
            if k=='o':
                q=C[c]; q[0]+=1; 
                if e0==e0 and e1==e1 and s0>0 and s1>0: q[1]+=(e1-e0)/M[c]; q[2]+=s0; q[3]+=s1; q[4]+=1
                q[5]+=fl
        r['moved']+=mv; r['moved_ord']+=mv and k=='o'
    q=[(abs(v[1]/v[4]),abs(v[3]/v[2]-1),v[4],c) for c,v in C.items() if v[4]]
    r['cells_ord']=len(q); r['mean_shift']=max([a[0] for a in q],default=0); r['mean_se']=max([a[1] for a in q],default=0)
    r['per']=sorted({a[2] for a in q}); return r
if __name__=='__main__':
    S=sys.argv[1:] or sorted(os.listdir(P+'reach/base'))
    for s in S:
        r=one(s)
        if r['moved'] or r['withheld'] or sys.argv[1:]: print(json.dumps(r),flush=True)
