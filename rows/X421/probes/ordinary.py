from check import sample, fit, gaps

def show(x):
    return (x.psi, x.std_error, x.ci if x.supplies_inference else None,
            x.inference, x.support.label)

for i in range(8,16):
    d,e = sample(i,980,60)
    a,u = fit(d,None,.5)
    b,v = fit(e,None,.5)
    print(i,*gaps(a,b),sum(x.supplies_inference for x in a),
          sum(x.supplies_inference for x in b),u,v)
    if i==8:
        for x,y in zip(a,b):
            print(x.name,show(x),show(y))
