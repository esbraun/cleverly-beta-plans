"""lawsr.py I K N: registered primary draws of law_s; withheld or not, at the bound and unclipped."""
import sys; I,K,N=map(int,sys.argv[1:4]); sys.argv=["x","longitudinal-repeated-crossfit","1","/tmp/census/t1"]
src=open("/tmp/census/census2.py").read().split('KEY[0]="noseam"')[0]; exec(src)
import tests.studies.longitudinal_repeated_crossfit as S
rows=[]
def go(fr,r,b=None):
    n0=len(REC)
    if b is None: f=S.fit_scenario("law_s",fr,random_state=r)
    else:
        old=S.LTMLE.__init__
        def ini(self,*a,**k): k["g_bounds"]=b; old(self,*a,**k)
        S.LTMLE.__init__=ini
        try: f=S.fit_scenario("law_s",fr,random_state=r)
        finally: S.LTMLE.__init__=old
    return f,REC[n0:]
for r in range(I,N,K):
    fr=S.ilaw.sample(S.ilaw.LAW_D,8000,int(np.random.SeedSequence([340,77,r]).generate_state(1)[0])); f,D=go(fr,r); g,_=(go(fr,r,(1e-6,1.)) if any(z[5]>0 for z in D) else (f,0))
    for nm in f.estimates:
        c=[z for z in D if z[3]==nm]; e,u=f.estimates[nm],g.estimates[nm]; t=S.TRUTHS["law_s"][nm]
        rows.append(dict(r=r,name=nm,R=min(z[6] for z in c),wh=any(z[9] for z in c),clip=max(z[5] for z in c),c=e.plugin_interval[0]<=t<=e.plugin_interval[1],u=u.plugin_interval[0]<=t<=u.plugin_interval[1],se=e.plugin_std_error,seu=u.plugin_std_error,psi=e.psi,psiu=u.psi,t=t))
    pd.DataFrame(rows).to_pickle(f"/tmp/census/ls_{I}.pkl")
