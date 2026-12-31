from small import *
import cleverly.effect_curves as ec
import cleverly.targets.base as tb
original=ec.score_assessment,tb.effect_modification_coefficients
install()
changed=ec.score_assessment,tb.effect_modification_coefficients
warnings.simplefilter("ignore")

def compare(d,proj,learner,**kw):
    out=[]
    for funcs in [original,changed]:
        ec.score_assessment,tb.effect_modification_coefficients=funcs
        history.clear()
        try:
            z=fit(d,True,proj,learner,**kw)
            out.append(list(z.estimates.values()) if proj else [b for _,_,b in z.rows()])
        except Exception as err: out.append(type(err).__name__)
    return out
if __name__=="__main__":
    t.mode="safe"
    out=Path(__file__).with_name("paired.txt")
    for law in ("ordinary","scope","random"):
        for n in ((600,120,80) if law=="ordinary" else (40,120,600)):
            for proj in (False,True):
                key=f"{law} {n} {proj} "
                if out.exists() and any(line.startswith(key) for line in out.read_text().splitlines()): continue
                start=time.process_time()
                c=Counter()
                examples={}
                for j in range(30 if law=="ordinary" else 150):
                    if law=="ordinary":
                        t.g=.5
                        d=sample(j,n)
                        learner=LogisticRegression()
                    else:
                        d=draw(j,n,law=="random")
                        learner=Fixed()
                    a,b=compare(d,proj,learner)
                    if history:
                        m,k,neg=history[-1]
                        c["read"]+=1
                        if m<=0: c["nonPD"]+=1
                        if k<1: c["blend"]+=1
                    if isinstance(a,str) or isinstance(b,str):
                        c[str((a if isinstance(a,str) else "ok",b if isinstance(b,str) else "ok"))]+=1
                        continue
                    c["fit"]+=1
                    for col,(x,y) in enumerate(zip(a,b,strict=True)):
                        assert x.psi==y.psi
                        label="slope" if col==len(a)-1 else "other"
                        if x.supplies_inference:
                            c[label+" intervals"]+=1
                            if not y.supplies_inference:
                                c[label+" lost"]+=1
                                examples.setdefault(label,(j,col,x.psi,x.ci,x.deciding_df,y.deciding_df,y.inference))
                            elif abs(x.std_error-y.std_error)>1e-10: c[label+" moved"]+=1
                        elif y.supplies_inference: c[label+" gained"]+=1
                        if x.support.label!=y.support.label: c["support"]+=1
                line=key+str(dict(c))+" examples "+str(examples)+" CPU %.2f"%(time.process_time()-start)
                print(line,flush=True)
                with out.open("a",newline="\n") as f: print(line,file=f)
