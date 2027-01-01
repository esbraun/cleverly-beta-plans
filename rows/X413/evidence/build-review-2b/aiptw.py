"""AdaptiveIPTW, default form, on sound laws where no limit touches a chance: does limits_bind fire? python aiptw.py draws"""
import sys; from more import *; from multiprocessing import Pool
ex=lambda z:1/(1+np.exp(-z))
def one(z):
    i,n,b=z; r=np.random.default_rng([77,i]); x=r.normal(size=(n,3)); g=ex(b*x[:,0]+(.3*x[:,1]-.3*x[:,2])); a=r.binomial(1,g); y=r.binomial(1,ex(-1+.5*x[:,0]+.4*a)); D=pd.DataFrame(x,columns=list("UVW")).assign(A=a,Y=y); out=[]
    for form in("default","one_step"):
        f,c,l=cap(lambda:Es.AdaptiveIPTW(cross_fit=False,estimands=("ey1","ey0","ate"),outcome_learner=S.logistic(),treatment_learner=S.logistic(),random_state=1,**({} if form=="default" else {"form":form})).fit(D,outcome="Y",covariates=list("UVW"),treatment="A").single())
        p=np.asarray(f.nuisance.propensity.values); lo=5/(np.sqrt(n)*np.log(n)); out.append((n,b,form,int((p<lo).sum()),l["arm 1"],l["arm 1"]>=.65,c["arm 1"][1]))
    return out
if __name__=="__main__":
    with Pool(4) as p: o=pd.DataFrame([x for y in p.map(one,[(i,n,b) for n,b in((500,0.),(2000,.5),(1000,1.),(10000,.5))for i in range(int(sys.argv[1]))]) for x in y],columns="n b form rows_at_limit limit_bias fires shift".split())
    print(o.groupby(["n","b","form"]).agg({"rows_at_limit":"median","limit_bias":["median","max"],"fires":"mean","shift":"median"}).round(3).to_string())
