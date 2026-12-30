import sys,tempfile,json,shutil,contextlib,io
from types import SimpleNamespace
from pathlib import Path
import numpy as np,pandas as pd,pyarrow as pa
pa.set_cpu_count(1);pa.set_io_thread_count(1)
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parents[1]/'probes/floors'))
import measure_six as m
S,K=m.S,m.K
m.RECORD=Path('tmle')/m.RECORD
code={'commit':'fixture','versions':{}}
t=m.declare()
g=K.gates_of(t,m.SPEC)
keys=m.active(t)
print('keys',len(S.keys(m.SPEC)),len(m.pilot_keys()),len(keys),list(map(len,m.required(t).values())))
def trial(label,f):
    try:f()
    except (ValueError,FileNotFoundError,AssertionError,KeyError) as e: print(label,'refused',type(e).__name__)
    else:print(label,'ACCEPTED')
def moments(n):
    i=np.arange(n)
    e=np.random.default_rng(337).normal(size=n)
    frame=pd.DataFrame(dict(estimate=e,truth=0.,replicate=i,cell='a'))
    for arm in K.ARM_NAMES:
        se=(.55 if arm==K.fm.CONTROL_ARM else 1.)*(1+.05*np.sin(i+(arm==K.fm.CONTROL_ARM)))
        for k,v in dict(std_error=se,covered=np.abs(e)<2*se,half_width=2*se,rejected=np.abs(e)>2*se,withheld=0).items():frame[k+'__'+arm]=v
    blocks=[]
    for b,(lo,hi) in enumerate(zip((0,100,*m.seq.LOOKS),(100,*m.seq.LOOKS))):
        if lo>=n:break
        z=K.fm.moments(frame.iloc[lo:hi].reset_index(drop=True),arms=K.ARM_NAMES,audit=100)
        if b:z=K.reshift(z,pd.Series({'a':blocks[0]['shift'].iloc[0]}))
        blocks.append(z.assign(block=b))
    return pd.concat(blocks,ignore_index=True)
def write(df,path):df.to_csv(path,index=False,lineterminator='\n')
def empty(path):write(pd.DataFrame(columns=S.LOST_COLUMNS),path/'property-lost.csv')
def timing(key,counts):
    return pd.DataFrame([dict(fit=f,design=key[0],sizes=key[1],clusters=key[2],replicates=n,g_bounds=S.bound_label(f)) for f,n in counts.items()])
with tempfile.TemporaryDirectory(dir=base) as tmp:
    root=Path(tmp)
    a=SimpleNamespace(output=root,frozen=True,commit='fixture')
    folder=m.space(a);folder.mkdir()
    write(t,folder/'gates.csv')
    (root/'run.json').write_text(json.dumps(code))
    trial('empty fresh',lambda:m.declare(m.committed().iloc[:0]))
    write(t[~t.sizes.isin(S.STEP_LAWS)],folder/'gates.csv')
    trial('cached without steps',lambda:m.table_of(a,code))
    write(t.assign(licensed=False),folder/'gates.csv')
    trial('cached licences',lambda:m.table_of(a,code))
    write(t,folder/'gates.csv')
    old=m.committed()
    print('flags deletion',m.same_flags(old.iloc[1:],old))
    orig=m.RECORD
    m.RECORD=root
    write(old[~old.sizes.isin(S.STEP_LAWS)],root/m.P.GATES)
    short=m.declare(old[~old.sizes.isin(S.STEP_LAWS)])
    print('committed missing entire step laws',len(m.active(short)),[len(v) for v in m.required(short).values()])
    print('still covers ladders',all({c.split('__j')[-1] for c in v}=={c.split('__j')[-1] for c in m.required(t)[k]} for k,v in m.required(short).items()))
    trial('pin committed step pairs',lambda:pd.testing.assert_frame_equal(m.committed().sort_values(m.NAMES).reset_index(drop=True),old.sort_values(m.NAMES).reset_index(drop=True)))
    m.RECORD=orig
    z=moments(400)
    key=m.pilot_keys()[3]
    cells=K.stems_by_fit(key,m.SPEC)
    here=root/'pilot'/S.key_label(key);here.mkdir(parents=True)
    stamp=m.pilot_stamp(key,'pilot','scaled',code)
    pm=pd.concat([z.assign(cell=c) for group in cells.values() for c in group],ignore_index=True)
    def pilot(data=pm,n=400):
        write(timing(key,dict.fromkeys(cells,n)),here/'key.csv')
        empty(here);data.to_parquet(here/'property-moments.parquet',index=False)
        (here/'done').touch();m.seal(here,stamp)
    def readpilot():return m.pilot_cells(root,'pilot','scaled',[key],code)
    pilot();print('sound pilot',len(readpilot()))
    pilot(n=200);trial('200',readpilot)
    pilot(pm.iloc[2:]);trial('missing moments',readpilot)
    pilot();print('fresh paired ratio',readpilot().paired_ratio.iloc[0])
    stale=pm.copy()
    for c,power in [('qi1',1),('qi2',2),('qic',1)]:stale[c]*=1.8**power
    pilot(stale);m.seal(here,m.pilot_stamp(key,'step','step',code));trial('pilot stream',readpilot)
    (here/m.SEAL).unlink()
    S.key_rows=lambda *args,**kw: (_ for _ in ()).throw(AssertionError('no draws'))
    m._pilot_key(key,'pilot','scaled',root,code)
    print('unsealed step relabelled scaled',len(readpilot()),'paired ratio',readpilot().paired_ratio.iloc[0])
    def safe():
        if (here/'done').exists():m.check_seal(here,stamp)
    (here/m.SEAL).unlink();trial('require seal before resume',safe)
    key=next(k for k in keys if k[0]=='k1_l2_none_end' and k[2]==12 and k[1]=='equal40')
    cells=K.stems_by_fit(key,m.SPEC,g)
    print(key)
    here=folder/'keys'/S.key_label(key);here.mkdir(parents=True)
    stamp=m.key_stamp(key,g,code)
    z=moments(8000)
    arm='hits__'+K.fm.POSITIVE_ARM
    held=K.holding(cells,g)
    fit=next(iter(held))
    target=next(c for c in held[fit] if not g(c).heavy and "ate_" in c)
    other=next(c for c in held[fit] if c!=target)
    data=pd.concat([z.assign(cell=c) for group in cells.values() for c in group],ignore_index=True)
    data.loc[(data.cell==target)&(data.block<=1),arm]=data.loc[(data.cell==target)&(data.block<=1),"present"]*.93
    data.loc[(data.cell==target)&(data.block==2),arm]=0
    data.loc[(data.cell==target)&(data.block==3),arm]=990
    data.loc[data.cell==other,arm]=data.loc[data.cell==other,'present']*.9
    lost=pd.DataFrame(columns=S.LOST_COLUMNS)
    def replay(data):
        looks,counts=K.replay(key,data,lost,spec=m.SPEC,gates=g)
        mm=pd.concat([data[data.cell.isin(cells[f])&(data.block<=m.seq.LOOKS.index(n)+1)] for f,n in counts.items()])
        print('target',target,looks[looks.cell==target][['look','decision','G1_pass_bound','C2_pass_bound','C1_pass_bound','G2-_pass_bound','G2+_pass_bound','lost_pass_bound','se_kurtosis']].values.tolist(),counts)
        return looks,counts,mm
    def put(looks,counts,mm):
        write(looks,here/K.LOOKS_FILE);write(timing(key,counts),here/'key.csv')
        empty(here);mm.to_parquet(here/'property-moments.parquet',index=False)
        (here/K.STATE).write_text(json.dumps(dict(stamp=stamp,records=json.loads(looks.to_json(orient='records')))))
        (here/'done').touch();m.seal(here,stamp)
    def read():return m.looks_of(folder,t,key,code)
    looks,counts,mm=replay(data)
    put(looks,counts,mm);print('sound key',len(read()))
    for label,damaged in [('deleted',looks.iloc[:-1]),('duplicate',pd.concat([looks,looks.iloc[:1]])),('foreign',looks.assign(cell='foreign')),('false pass',looks.assign(decision='pass')),('changed bound',looks.assign(C2_pass_bound=.5))]:
        put(damaged,counts,mm);trial(label,read)
    put(looks,counts,mm.iloc[1:]);trial('short moments',read)
    put(looks,counts,mm)
    (here/K.STATE).write_text(json.dumps(dict(stamp=dict(stamp,stream='pilot'))));m.seal(here,stamp)
    trial('wrong state',read)
    print('compare deleted',m.same_looks(looks.iloc[:-1],looks,set(looks.cell)))
    print('compare NaN',m.same_looks(looks.assign(C2_pass_bound=np.nan),looks,set(looks.cell))[:1])
    bad=data.copy()
    pick=bad.cell==target
    bad.loc[pick,'block']=bad.loc[pick,'block'].replace({2:3,3:2})
    alt=replay(bad)
    put(*alt);print('reordered accepted',len(read()))
    def decision(looks):
        return looks.loc[looks.cell==target,'decision'].iloc[-1]
    print('registered vs accepted',decision(looks),decision(read()))
    def prefix(frame):
        for i,n in enumerate(m.seq.LOOKS,1):
            if n>counts[fit]:break
            have=frame[(frame.cell==target)&(frame.block<=i)][['present','rid1','rid2']].sum()
            assert np.array_equal(have,[n,n*(n-1)//2,n*(n-1)*(2*n-1)//6]),'prefix IDs'
    prefix(mm);trial('prefix check',lambda:prefix(alt[2]))
