import json,sys,glob,math
L=lambda t:{tuple(r[:4]):r[4] for f in sorted(glob.glob(f'{sys.argv[1]}/{t}-msm-?')) for l in open(f) for r in [json.loads(l)]}
a,b=L('main'),L('rule'); assert a.keys()==b.keys(),(len(a),len(b))
print('default fits',sum(k[3]==0 for k in a),'refused',sum(k[3]==0 and isinstance(v,str) for k,v in a.items()),'that differ',sum(a[k]!=b[k] for k in a if k[3]==0))
for t,x in(('main',a),('rule',b)):
    e=[math.sqrt(v[n][2]/x[(*k[:3],0)][n][2])-1 for k,v in x.items() if k[3] and isinstance(v,dict) and isinstance(x[(*k[:3],0)],dict) for n in v]
    print(t,'limited, SE error',len(e),'min %.4g max %.4g'%(min(e),max(e)))
