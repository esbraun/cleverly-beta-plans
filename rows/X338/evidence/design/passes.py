import json,numpy as np
from scipy.stats import binom,betabinom
from tests.studies import msm_cumulative_bound as st, _msm_cumulative_bound_law as law
N2COV=0.949875
R=json.load(open("rates.json"))
e=[json.loads(l) for l in open("../../probes/E2more.jsonl")]; e=[x for x in e if x]
E=json.load(open("../../probes/E2.json"))["groups"]["shown"]
sh=[x for x in e if x["shown"]]
e2n=E["n"]+len(sh);e2h=E["bounded"]+sum(x["hit"] for x in sh);e2r=E["reference"]+sum(x["reference"] for x in sh);tot=2000+len(e)
print("E2 pooled",tot,"shown",e2n,"hit",e2h,e2h/e2n,"ref",e2r,e2r/e2n,"max id",max(x["id"] for x in e), "withheld hit/ref",713+sum(x["hit"] for x in e if x["caught"]),725+sum(x["reference"] for x in e if x["caught"]),763+sum(x["caught"] for x in e),"added",1+sum(x["added"] for x in e))
f=lambda t,g,k:(R[t][g][k]*R[t][g]["n"],R[t][g]["n"])
sel=lambda t,g:(R[t][g]["n"],R[t]["n"])
C=lambda cov,av,miss:dict(available=av,coverage=cov,miss=miss)
S=lambda cov,av,ret:dict(available=av,coverage=cov,retained=ret)
inv=lambda t:tuple([R[t]["caught"]["n"]*(1-R[t]["caught"]["hit"]),R[t]["caught"]["n"]])
one=(60000,60000)
D={"C1":C(f("C1:S1","caught","ref"),sel("C1:S1","caught"),inv("C1:S1")),
"C2":C((1899,2000),(2000,2000),(342,2000)),"C3":C((1900,2000),(2000,2000),(319,2000)),
"C4":C(f("C4:never","caught","ref"),sel("C4:never","caught"),inv("C4:never")),"C5":C(f("C5:dose","caught","ref"),sel("C5:dose","caught"),inv("C5:dose")),
"C6":C((.9485*8000,8000),(100,100),(21,100)),"C7":C((.944125*8000,8000),(100,100),(31,100)),
"C8":C((.9465*8000,8000),(100,100),(81,100)),"I8":C((.94375*8000,8000),(100,100),(47,100)),"C9":C((1910,2000),(2000,2000),(311,2000)),
"S1":S(f("C1:S1always:S0","shown","hit"),one,one),"S2":S(f("C1:S1always:S0","shown","hit"),(30,30),(30,30)),"S3":S(f("C1:S1always:S0","shown","hit"),(30,30),(30,30)),
"S4":S(f("C4:S4second","shown","hit"),one,one),"N1":S(f("N1:always:S1","shown","hit"),one,one),"N2":S((N2COV*8000,8000),(30,30),(30,30)),
"O":S((.941875*8000,8000),(120,120),(7988,8000)),
"E1":dict(shown=sel("E1:dose","shown"),withheld=sel("E1:dose","caught"),coverage=f("E1:dose","shown","hit"),reference=f("E1:dose","shown","ref")),
"E2":dict(shown=(e2n,tot),withheld=(tot-e2n,tot),coverage=(e2h,e2n),reference=(e2r,e2n)),
"Mix":dict(withheld=sel("Mix","caught"),shown=sel("Mix","shown"),added=sel("Mix","added"),shown_coverage=f("Mix","shown","hit"),added_coverage=f("Mix","added","hit"))}
rng=np.random.default_rng(3);B=20000
small={"C6","C7","C8","I8","S2","S3","N2","O"} # availability only seen in small screens; structural R,H far from cuts
def study(over={},pil={},verbose=True):
    miss=np.zeros(B);each=np.ones(B,bool);wd=0.;allpass=np.ones(B,bool)
    for key,d in D.items():
        own=np.zeros(B)
        share=None
        for g in st.gates(key):
            n,k=over.get((key,g.name),(g.n,g.minimum)); h,m=d[g.name]
            if m<=200 and h==m: p=np.full(B,.9995)      # far from the cut in every screen
            else: p=rng.beta(h+.5,m-h+.5,B)
            N1=pil.get(key,st.sizes(key)[0]); 
            if g.group!="all": 
                s=dict(E1=.4217,E2=e2n/tot,Mix=.3749 if g.group=="shown" else .3504).get(key,1.)
                N1=int(N1*s)
            x=rng.binomial(N1,p); ux,ix=np.unique(x,return_inverse=True); pred=betabinom.sf(k-1,n,ux+.5,N1-ux+.5)[ix]; dec=rng.binomial(n,p)>=k
            own+=1-pred;allpass&=dec
            if verbose: 
                q=h/m if not(m<=200 and h==m) else .9995
                if g.null is not None or pred.mean()<.9999: print(f"{key:4s}{g.name:16s} rate {q:.4f} ({m:.0f}) need {k/n:.4f} plug-in {binom.sf(k-1,n,q):.5f} posterior {dec.mean():.5f} | pilot pred mean {pred.mean():.4f} P(pred>=.90) {(pred>=.9).mean():.4f}")
        each&=own<=.10;miss+=own
        if verbose: print("   ",key,"P(pilot stream demand met)",(own<=.10).mean())
    print("DECLARED all pass",allpass.mean(),"| pilot: every stream>=.90",each.mean()," whole>=.90",(miss<=.10).mean(),"median whole",1-np.median(miss))
study()
def kmin(n,p0): return int(binom.ppf(.995,n,p0))+1
for qe,qa,qs,pm,pe in [(9000,27000,29000,30000,12000),(9000,27000,29000,80000,12000),(12000,27000,29000,80000,12000),(12000,27000,29000,80000,30000)]:
    ov={("Mix","shown_coverage"):(qs,kmin(qs,.9)),("Mix","added_coverage"):(qa,kmin(qa,.9))}
    for k in("E1","E2"): ov[k,"coverage"]=(qe,kmin(qe,.9)); ov[k,"reference"]=(qe,kmin(qe,.925))
    print("\nquota E",qe,"Mix added",qa,"shown",qs,"pilot Mix",pm,"E",pe,{k:v[1] for k,v in ov.items()});study(ov,{"Mix":pm,"E1":pe,"E2":pe},False)
print("quota supply: P(E1 shown>=12000)",binom.sf(11999,30000,.4217),"Mix added>=27000",binom.sf(26999,80000,.3504),"shown>=29000",binom.sf(28999,80000,.3749))
for sc in(.9118,.9133): print("Mix",sc,"declared",binom.sf(18109,20000,sc))
