"""A short step cap beside a bound that never binds: how often does the alert come with a converged full fit?"""
import sys; case=sys.argv[1]; sys.argv=["x",case,"0"]
exec(open(__import__("pathlib").Path(__file__).with_name("own.py")).read().split("rows = []")[0])
for cap in (2,3,5):
    n=a=f=b=0; r=[]
    for s in range(12):
        kw,nb,data=make(case,s); x,refs,ws=fit(LTMLE(node_bounds=nb,max_iter=cap,**kw),data); z,_,_=fit(LTMLE(max_iter=cap,**kw),data)
        h=any(witness(q) for q in refs); n+=1; a+=h; f+=h and x.converged
        if h and x.converged: r+=[v.std_error/z.estimates[k].std_error for k,v in x.estimates.items() if v.supplies_inference and z.estimates[k].std_error]
    print(case,"max_iter",cap,"fits",n,"alert",a,"alert with converged full fit",f,"ratios",[round(min(r),3),round(max(r),3)] if r else None,flush=True)
