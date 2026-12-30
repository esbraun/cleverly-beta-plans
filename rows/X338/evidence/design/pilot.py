import re
src=open("passes.py").read().split("def study(")[0]
exec(src)
B=20000
def kmin(n,p0): return int(binom.ppf(.995,n,p0))+1
RA=(R["Mix"]["shown"]["hit"]*R["Mix"]["shown"]["n"]-R["Mix"]["added"]["hit"]*R["Mix"]["added"]["n"])/(R["Mix"]["shown"]["n"]-R["Mix"]["added"]["n"]); print("Mix shown with R>=.95: share",.3749-.3504,"coverage",RA)
def run(over,pil):
    tot=np.zeros(B);ok=np.ones(B,bool);dec=np.ones(B,bool);per={}
    for key,d in D.items():
        own=np.zeros(B);last=None
        for g in st.gates(key):
            if g.null is None: continue
            n,k=over.get((key,g.name),(g.n,g.minimum));h,m=d[g.name];N1=pil.get(key,st.sizes(key)[0])
            p=np.full(B,.9995) if m<=200 and h==m else rng.beta(h+.5,m-h+.5,B)
            if g.group!="all": N1=int(N1*dict(E1=.4217,E2=e2n/tot_).get(key,1.)) if key!="Mix" else int(N1*.3504)
            x=rng.binomial(N1,p);M=N1
            if key=="Mix":
                if g.name=="shown_coverage":
                    n0=pil.get(key,30000);a=int(n0*.3504);b=int(n0*.0245);xa=rng.binomial(a,rng.beta(*[d["added_coverage"][0]+.5,d["added_coverage"][1]-d["added_coverage"][0]+.5],B));x=xa+rng.binomial(b,RA,B);M=a+b
                else: x=xa
            u,i=np.unique(x,return_inverse=True);own+=1-betabinom.sf(k-1,n,u+.5,M-u+.5)[i];dec&=rng.binomial(n,p)>=k
        per[key]=(own<=.1).mean();ok&=own<=.1;tot+=own
    print({k:round(v,3) for k,v in per.items() if v<.995},"declared",dec.mean(),"each",ok.mean(),"whole>=.90",(tot<=.1).mean(),flush=True)
tot_=5572 if False else tot
q={}
def Q(qe,qa,qs):
    ov={("Mix","shown_coverage"):(qs,kmin(qs,.9)),("Mix","added_coverage"):(qa,kmin(qa,.9))}
    for k in("E1","E2"): ov[k,"coverage"]=(qe,kmin(qe,.9)); ov[k,"reference"]=(qe,kmin(qe,.925))
    return ov
cost=dict(zip("C1 C2 C3 C4 C5 C6 C7 C8 I8 C9 S1 S2 S3 S4 N1 N2 O E1 E2 Mix".split(),"C1 C2 C3 C4 C5 C6 C7 C8 C8 G1 C1 C2 C3 C4 N1 N2 rare E1 E2 mix".split()))
def price(p): 
    PB='../../probes/'
    return sum(p.get(k,st.sizes(k)[0])*np.mean([json.loads(l)["sec"] for l in open(PB+v+".jsonl")]) for k,v in cost.items())/3600
for nm,ov,p in [("as is",{},{}),("quota only",Q(12000,27000,29000),{}),
 ("quota+Mix 150k",Q(12000,27000,29000),dict(Mix=150000)),
 ("quota+Mix150k,E1 30k,O,N1 16k",Q(12000,27000,29000),dict(Mix=150000,E1=30000,O=16000,N1=16000)),
 ("... + C1,C7,I8 12k",Q(12000,27000,29000),dict(Mix=150000,E1=30000,E2=20000,O=16000,N1=16000,C1=12000,C7=12000,I8=12000)),
 ("... E1 40k Mix200k C1,C7,I8,C2,C3 12k",Q(12000,27000,29000),dict(Mix=200000,E1=40000,E2=20000,O=20000,N1=16000,C1=16000,C7=12000,I8=12000,C2=12000,C3=12000)),
 ("same pilots, old quotas",{},dict(Mix=200000,E1=40000,E2=20000,O=20000,N1=16000,C1=16000,C7=12000,I8=12000,C2=12000,C3=12000))]:
    print(nm,"pilot CPU h %.1f"%price(p),end=" ");run(ov,p)
import sys;sys.path.insert(0,".");import fast as F
for key,a0,d_,n,pl in(("C1,S1,N1",-.15,.8,16000,[(0,0),(1,1)]),("C4,C5,S4,E1",.4,0,6000,F.plans4)):
    c=F.probs(a0,d_).sum(-1)*n; print(key,"smallest expected follower cell",min(c[:,:,a,:,b].min() for a,b in pl))
for key,b,s in(("C2/C3 per training fold",0,0),):
    c=F.probs(-.15,.8).sum(-1)*16000*.8; print(key,min(c[:,:,a,:,a].min() for a in(0,1)))
print("H-only rule: E1 shown share",.42167-.10255,"-> P(quota 9000)",binom.sf(8999,30000,.31912),"E2",438/2000,binom.sf(8999,30000,.219)); print("R-only rule: Mix shown share",.0245,"-> of 80000",.0245*80000)
