import json,os,math,sys
import importlib.util as iu
H='/tmp/x337p/reach/head/';B='/tmp/x337p/reach/base/'
ID={"property","cell","scenario","estimand","replicate","role"}
def num(v): return float(v) if isinstance(v,(int,float)) else math.nan
res=[]
for s in sorted(os.listdir(B)):
    st=dict(n=0,near=0,far=0,farmv=0,mv=0,cells=set(),z=0,d=0,rows=0,rmv=0,flip=0,oth=0,err=0); mvc={}
    for f in os.listdir(B+s):
        h=json.load(open(H+s+'/'+f)); b=json.load(open(B+s+'/'+f)); st['n']+=1
        near=h['approach'] is not None and h['approach']<5e-4; st['near']+=near; st['far']+=not near
        if h['error']!=b['error']: st['err']+=1
        key=lambda r:(r.get('property'),r.get('cell'),r.get('scenario'),r.get('estimand'),r.get('implementation'),r.get('band'))
        hr=h['rows'];br=b['rows']; moved=len(hr)!=len(br) or h['error']!=b['error']
        for x,y in zip(hr,br):  # rows in one order
            st['rows']+=1; se=num(y.get('std_error')); 
            dif={k for k in set(x)&set(y)-ID if 'seconds' not in k and x[k]!=y[k] and not (isinstance(x[k],float) and isinstance(y[k],float) and (math.isnan(x[k]) and math.isnan(y[k]) or abs(x[k]-y[k])<=1e-9*max(1,abs(y[k]))))}
            if dif:
                moved=True; st['rmv']+=1; c=f"{x.get('property') or x.get('scenario')}/{x.get('cell') or x.get('estimand')}"
                d=abs(num(x.get('estimate'))-num(y.get('estimate'))); z=d/se if se and se>0 else math.nan
                m=mvc.setdefault(c,[0,0,0]); m[0]+=1; m[1]=max(m[1],z if z==z else 0); m[2]+=x.get('covered')!=y.get('covered')
                st['flip']+=x.get('covered')!=y.get('covered'); st['z']=max(st['z'],z if z==z else 0); st['d']=max(st['d'],d if d==d else 0)
                if not dif&{'estimate','std_error'}: st['oth']+=1
        st['mv']+=moved; st['farmv']+=moved and not near
    print(f"{s}: keys {st['n']} near {st['near']} moved {st['mv']} (far moved {st['farmv']}/{st['far']}) rows {st['rmv']}/{st['rows']} cells {len(mvc)} maxz {st['z']:.2g} maxd {st['d']:.2g} flips {st['flip']} err {st['err']} other {st['oth']}")
    if '-v' in sys.argv:
        for c,m in sorted(mvc.items(),key=lambda t:-t[1][1])[:6]: print('    ',c,m)
