"""Score inputs for the second attempt. Refit weights are explicit new calls."""
from routes import frame, pattern, capture, np, inter, slope, fit, _jk1, pd, ReplicateDesign
from centred import trial, base, centre

d=frame(pattern(1200,0.,1.))
b=d.S.to_numpy()
(f,data,_),kw=capture(d)
for name,s in [('binary',b), ('narrow',1+1e-8*b), ('hours',1.7e18+3.6e12*b),
               ('days',1.7e18+86400e9*b),('rounded',1+1e-17*b)]:
    span=np.ptp(s)
    for u in [1e-12,1.,1e12]:
        try:
            a=trial(f,data,{"S":s*u},**kw)
            e=a[slope]
            print(name,u,e.psi*u*span,e.plugin_std_error*u*span,a[inter].psi,a[inter].plugin_std_error,a.status)
        except Exception as err: print(name,u,str(err)[:100])
for scale in ['difference','log_ratio']:
    for u in [1.,1e-12,1e12]:
        s=.15+.25*d.W.to_numpy()
        z=.08+.22*d.W.to_numpy()**2+.02*b
        a=trial(f,data,{"S":s*u,"Z":z/u},scale=scale)
        print('pair',scale,u,a[slope].psi*u,a[slope].plugin_std_error*u,
              a.compared['calibration[Z]'].psi/u,a.span['rank'],a.status)
w=d.assign(wt=np.where(d.index%12==0,0.,1.+d.index%3))
(f,data,_),kw=capture(w,design=dict(weights="wt"))
for v in (0.,1e18):
    a=trial(f,data,{"S":np.where(w.wt==0,v,b)},**kw)
    print('off mass',v,a[slope].psi,a[slope].plugin_std_error)
jk=_jk1(d.psu.to_numpy())
for k in [0,1,2]:
    w=d.assign(wt=jk[:,k],S=.1+.25*d.W+.1*b)
    (f,data,sc),kw=capture(w,design=dict(weights='wt'))
    print("refit",k,centre(sc['S'],data.weights)[1][0,1],centre(sc['S'],data.weights)[1][1,1],
          [trial(f,data,{'S':u*sc['S']},**kw)[slope].psi*u for u in [1.,1e-12,1e12]])
columns=pd.DataFrame(jk,columns=[f"r{i}" for i in range(40)])
for design,opts in [(dict(cluster='psu'),dict(cluster_variance='jackknife')),
                    (dict(weights='wt',replicates=ReplicateDesign(tuple(columns),'JK1')),dict(replicate_variance='refit'))]:
    try: fit(pd.concat([d,columns],axis=1),fixed=True,design=design,**opts)
    except Exception as e: print(opts,type(e).__name__,str(e)[:150])
