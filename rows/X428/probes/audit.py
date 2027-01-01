from check import check,samples,np,pd,sys


def prefix(key,mass,read,limit):
    i = np.argsort(-key)
    z = key[i]
    ends = np.r_[np.flatnonzero(abs(np.diff(z))>1e-9*np.maximum(z[:-1],z[1:]))+1,len(z)]
    return np.interp(limit,np.r_[0,mass[i].cumsum()[ends-1]],np.r_[0,read[i].cumsum()[ends-1]])


def caution(d,info,xs):
    a,n,B,O = info["parts"]
    g = n.chances[0]
    pi = info["pi"]
    if pi is None:
        return "unknown"
    reasons = set()
    for j,key in [(0,"ey0"),(None,"ey_obs")]:
        ix = np.arange(len(d)),d.A.to_numpy() if j is None else j
        G = 1 if j is None else g[ix]
        h = G*pi[ix]
        c = 1/(G*n.response[ix])
        u = c*c*h
        se = xs[key].plugin_std_error
        if prefix(u,u,h,u.sum()/2)<12 or prefix(c,h,np.ones(len(d)),1)>len(d)*se:
            reasons.add("overlap")
        w = 1-h*c
        q = a.predictions[0][ix]
        if max(np.mean(np.maximum(w,0)-w*q),np.mean(w*q-np.minimum(w,0)))>.65*se:
            reasons.add("limits")
        obs = d.R.to_numpy().astype(bool)
        if j is not None:
            obs &= d.A.to_numpy()==j
        wt = c*obs
        if np.sum(wt)**2 < 160*(wt@wt):
            reasons.add("rows")
        if min((d.Y.to_numpy()[obs]==v).sum() for v in (0,1))<10:
            reasons.add("events")
    x = xs["par"]
    if (x.effective_clusters is not None and x.effective_clusters<20) or (x.design_df is not None and x.design_df<15):
        reasons.add("clusters")
    return "+".join(sorted(reasons))


for path in sys.argv[1:]:
    out = []
    for i,d,t,xs,info,ws in samples(path):
        why = caution(d,info,xs)
        for k in ["par","paf"]:
            x = xs[k]
            if x.supplies_inference and x.variance>0:
                vals = check(d,info,x,k,t[k],"ref_p2" in path)
                out.append([i,k,why,*vals,x.psi,x.std_error,x.effective_df])
    tab = pd.DataFrame(out,columns="i key reasons base cut row slope full oracle added guard psi se df".split())
    tab.to_csv(path+".csv",index=False)
    for key,v in tab.groupby("key"):
        silent = v[v.reasons==""]
        print(path,key,len(v),*v.iloc[:,3:11].sum().astype(int),len(silent),silent.base.sum(),
              silent.full.sum(),v.loc[~v.guard,"base"].sum(),round(v.df.median(),2),flush=True)
