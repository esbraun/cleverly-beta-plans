from attack import *
def events(j,n=200):
    rng=np.random.default_rng([392,j,18])
    v=rng.normal(size=n)
    a=rng.integers(2,size=n)
    y=rng.binomial(1,expit(-2.5+.5*v+a*(.2-.6*v)))
    return pd.DataFrame(dict(S=v,A=a,Y=y,p0=.5,p1=.5))
if __name__=="__main__":
    out=Path(__file__).with_suffix(".txt")
    for proj in (True,False):
        c=Counter()
        start=time.process_time()
        with out.open("a",newline="\n") as f:
            for j in range(150):
                d=events(j)
                a,b=compare(d,proj,LogisticRegression())
                if isinstance(a,str) or isinstance(b,str):
                    c[(str(type(a)),str(type(b)))]+=1
                    continue
                c["fit"]+=1
                for i,(x,y) in enumerate(zip(a,b)):
                    c["interval"]+=x.supplies_inference
                    if x.supplies_inference and not y.supplies_inference:
                        print("loss",proj,j,i,d.groupby("A").Y.sum().tolist(),report(x),report(y),history,file=f,flush=True)
                        c["lost"]+=1
                    if not x.supplies_inference and y.supplies_inference: c["gain"]+=1
            print(proj,c,time.process_time()-start,file=f,flush=True)
