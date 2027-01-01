from base import draw, fit, np
for n,o in [(600,.5),(200,2)]:
    for k in [True,False]:
        rows=[]
        for i in range(20):
            d,p=draw(i,n,o)
            pair=[]
            for c in [0,7]:
                f,w=fit(d.assign(Y=d.Y+c),p,k)
                e=f.estimates["ate"]
                pair.append([e.psi,e.std_error if k else 0])
                if not i:
                    print(n,k,c,*pair[-1],e.ci if k else "-",f.inference_status,e.support.label,w)
            rows.append(np.abs(np.subtract(*pair)))
        x=np.array(rows)
        print(n,k,(x>1e-7).sum(0),(x[:,0]>.01).sum(),x.max(0),flush=True)
