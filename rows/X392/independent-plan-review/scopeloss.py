"""Intervals lost on the six-point law of the scope, own seeds: plan and true matrix against main."""
import sys;sys.argv=["x","0"]
src=open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)),"scope.py")).read();exec(src[:src.index("def one")])
def cnt(n,R,lr,q0=q):
    for proj in(True,False):
        c=dict(fits=0,shown=0,lost=0,gain=0,tlost=0,tgain=0,cov=[],covn=[])
        for j in range(R):
            r=np.random.default_rng([556,n,j]);i=r.integers(6,size=n);a=r.integers(2,size=n)
            d=pd.DataFrame(dict(S=s[i],A=a,Y=r.binomial(1,q[i,a]),p0=.5,p1=.5));o=modes(d,q[i].sum(1),proj,("base","blend","truth"),learner=lr)
            if any(isinstance(v,str) for v in o.values()):continue
            c["fits"]+=1
            for k in(0,1):
                b,p,t=[not np.isnan(o[m][k][1]) for m in("base","blend","truth")]
                c["shown"]+=b;c["lost"]+=b and not p;c["gain"]+=p and not b;c["tlost"]+=b and not t;c["tgain"]+=t and not b
                if b and not p:c["cov"].append(o["base"][k][2]<=2*k<=o["base"][k][3])
        print(n,"P" if proj else "A",type(lr).__name__,{k:v for k,v in c.items() if k[:3]!="cov"},"lost ones covered",np.mean(c["cov"]) if c["cov"] else None,flush=True)
cnt(120,150,Fx());cnt(120,150,LogisticRegression());cnt(600,100,LogisticRegression())
