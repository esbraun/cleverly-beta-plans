from tilt import draw,witness,np
for n in [600,200,100]:
    seen=set()
    for j in range(150):
        d,p=draw(j,n,.5)
        b=witness(d,p,"B")
        if b[2]>1e-10: continue
        for f in "CJ":
            if f in seen: continue
            x=witness(d,p,f)
            if x[2]>1e-10:
                seen.add(f)
                print(n,j,f,p.min(),p.max(),b,x,witness(d,p,f,cap=1000),flush=True)
        if len(seen)==2: break
    if len(seen)==2: break
