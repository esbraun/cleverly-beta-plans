import json,collections,os,re,warnings; warnings.filterwarnings("ignore")
from tests.diagnostics.x337_outcome_floor import screen as S
R='/tmp/x337p/reach/head/'; al=sorted(os.listdir(R)); fam=[s for s in al if re.search('^learned|strat|arms|levels',s)]
done={}
for s in fam+[s for s in al if s not in fam]:
    try: st=S._held(s)
    except Exception as x: print(s,'ERR',flush=True); continue
    g=collections.OrderedDict()
    for li,L in enumerate(st.loops):
        for i,k in enumerate(L.keys): g.setdefault((li,)+tuple(L.cells_of(k)),[]).append(i)
    sec=[json.load(open(R+s+'/'+f)).get('seconds',0) for f in os.listdir(R+s)]; sec=sum(sec)/len(sec)
    b=600 if s in fam else 240; n=int(max(3,min(50,b/max(sec,1e-3)/len(g))))
    ks=[[k[0],v[int((j+.5)*len(v)/min(n,len(v)))]] for k,v in g.items() for j in range(min(n,len(v)))]
    done[s]=ks; json.dump(done,open('/tmp/x337p/wide.tmp','w')); os.replace('/tmp/x337p/wide.tmp','/tmp/x337p/wide.json'); print(s,len(g),n,len(ks),round(sec*len(ks)),flush=True)
