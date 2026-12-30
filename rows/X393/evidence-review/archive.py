import json,tarfile,statistics as s
t=tarfile.open('plans/rows/X393/probes/settle/draws.tar.xz')
def read(key):
    return [json.loads(line) for f in t.getnames() if f.startswith(key+'-') for line in t.extractfile(f)]
a,b=map(read,('main-screen','rule-screen'))
print('D1',len(a),sum(i['out']!=j['out'] for i,j in zip(a,b)),sum(v[3]!=None for i in a for v in i['out'].values()))
for mode in ['main','rule']:
    rows=read(mode+'-controls')
    base={(i['cell'],i['seed']):i['out'] for i in rows if not i['opts']}
    ratios=[(v[2]/base[i['cell'],i['seed']][k][2])**.5 for i in rows if i['opts'] for k,v in i['out'].items() if v[3]]
    print(mode,len(ratios),min(ratios),max(ratios))
    rows=read(mode+'-sampling')
    for key in ['default','sample_size','scaled_var']:
        z=[i[key] for i in rows]
        print(mode,key,len(z),round(s.mean(x[1] for x in z)/s.stdev(x[0] for x in z),4),sum(x[2][0]<=i['truth']<=x[2][1] for x,i in zip(z,rows)))
    print('D4',sum(x[1]!=None and x[1]==y[1] for _,x,y in read(mode+'-mixed369')))
