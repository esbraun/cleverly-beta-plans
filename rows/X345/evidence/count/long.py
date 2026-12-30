from point import *
# Candidate configurations from the preflight review. Rejoin to actual callbacks
# by their labels and test the follower masks against fresh preflight objects.
def candidates():
    seen=defaultdict(dict)
    for name in ('long','more'):
        for line in (D.parent.parent/'evidence-review/repeat'/f'{name}.txt').read_text().splitlines():
            if not line.startswith('[') or 'gaussian' not in line:continue
            k,p,g,cell,n,*_=json.loads(line)
            index=(k,'P' if p=='primary' else 'G',tuple(g))
            seen[index][tuple(cell[:2])]=n
    return seen
C=candidates()
extra=set()
for name in ('sequential_baselines_study','parametric_gformula_study','longitudinal_repeated_crossfit','categorical_incremental'):
    for phase in 'PG':
        for _,tags,n,_,desc,_ in json.loads((D/f'{name}.{phase}.json').read_text()):
            config=name,phase,tuple(tags)
            if config in C or not re.search(r'y\d{2,}$',desc):continue
            if name=='sequential_baselines_study':
                if 'gm' in tags[0]:continue
                labels=['treat_all','treat_none','rule']
            elif name=='parametric_gformula_study':labels=['pooled']
            elif name=='categorical_incremental':labels=['point']
            else:labels=['always','never'] if tags[0].endswith('_c') else ['natural course']
            C[config]={(label,3):n for label in labels}
            extra.add(config)
for name,horizon in [('b1',1),('d1',2)]:
    cfg=('cumulative_bound_omission','G',(name,'x340-run'))
    C[cfg]={(label,horizon):30000 if horizon==1 else 6000 for label in ('never','always')}
    extra.add(cfg)
def masks_long(k,config,f):
    x={str(c).upper():f[c].to_numpy() for c in f}
    if ('point',3) in C[config]:
        y=x['Y']
        for a in pd.unique(x['A']):
            yield (str(a),0),x['A']==a,y
            if 'V' in x:
                for v in pd.unique(x['V']):yield (str(a),str(v)),(x['A']==a)&(x['V']==v),y
        return
    for label,h in C[config]:
        y=x['Y'] if 'Y' in x else x[f'Y{h}']
        m=np.isfinite(y)
        if k!='parametric_gformula_study':
            for t in range(1,h+1):
                if label in ('always','never','treated','untreated','treat_all','treat_none'):
                    m &= x[f'A{t}']==int(label in ('always','treated','treat_all'))
                elif label=='treat then treat after an outcome':
                    m &= x[f'A{t}']==(1 if t==1 else x[f'Y{t-1}']>0)
                elif label=='rule' and k=='sequential_baselines_study':
                    m &= x[f'A{t}']==x['V']
                elif label=='half' and t in (1,3):m &= x[f'A{t}']==1
                elif label=='tilt_then_static' and t==3:m &= x['A3']==1
                elif label.startswith(('odds','natural','T_','per_node','half','tilt_then_static')):pass
                else:raise ValueError(label)
        yield (label,h),m,y
def validate(k,config,f,fit,key,drawn):
    import cleverly.longitudinal.estimator as e
    captured={}
    def watch(self,state):
        d=state.prepared
        assert d.family=='gaussian'
        for plan in state.plans:
            for h in state.horizons:
                m=(d.weights>0)&np.isfinite(d.outcome_at(h))
                if k!='parametric_gformula_study':m &= plan.masks(d).following(h)
                captured[plan.label,h]=m
        raise Stop
    fn=e._SequentialEstimator._fit_preflighted
    e._SequentialEstimator._fit_preflighted=watch
    try:fit(key,drawn)
    except Stop:pass
    finally:e._SequentialEstimator._fit_preflighted=fn
    for cell,m,y in masks_long(k,config,f):
        assert np.array_equal(captured[cell],m),(cell,m.sum(),captured[cell].sum())
def assess(k,config,f):
    low=10**9;hits=[]
    for cell,m,y in masks_long(k,config,f):
        z=y[m];low=min(low,len(z))
        if not len(z) or np.ptp(z)<=8*np.finfo(float).eps*np.nanmax(abs(y)):hits.append(cell)
    return low,hits
def run(k):
    mod=R[k].runner()
    for p in 'PG':
        if not any(x[:2]==(k,p) for x in C):continue
        for i,(keys,fit,draw,kw) in enumerate(loops(k,p)):
            for ix,(tag,own) in enumerate(groups(keys).items()):
                config=(k,p,tag)
                if config not in C:continue
                if 'fast' in sys.argv and (('law_ck' in tag) or (k=='longitudinal_repeated_crossfit' and tag[0] in ('law_c','calibration_c','band_c')) or (k=='learner_assessment_longitudinal' and p=='G')):continue
                path=D/f'{k}.{p}.{i}.{ix}.tsv'
                info=D/f'{k}.{p}.{i}.{ix}.pre'
                try:
                    if not info.exists():
                        drawn=draw(own[0]);f=frame(drawn)
                        assert set(C[config].values())=={len(own)}
                        if config not in extra:validate(k,config,f,fit,own[0],drawn)
                        info.write_text(str((list(f.columns),len(f),list(C[config]))),newline='\n')
                    old=path.read_text().splitlines() if path.exists() else []
                    if old and not path.read_bytes().endswith(b'\n'):
                        old.pop();path.write_text(''.join(x+'\n' for x in old),newline='\n')
                    start=int(old[-1].split('\t')[1]) if old else 0
                    if start==len(own):continue
                    with path.open('a',newline='\n') as out:
                        for j in range(start,len(own),100):
                            hits=[];low=10**9
                            for b,key in enumerate(own[j:j+100],j):
                                m,h=assess(k,config,frame(draw(key)))
                                low=min(low,m)
                                if h:hits.append((b,h))
                            print('/'.join(tag),b+1,low,json.dumps(hits),time.process_time(),file=out,sep='\t',flush=True)
                    print(k,p,tag,len(own),round(time.process_time()),flush=True)
                except Exception as ex:
                    print(k,p,tag,'unresolved',repr(ex)[:125],flush=True)
if __name__=='__main__':
    for k in sys.argv[1:]:
        if k=='fast':continue
        try:run(k)
        except Exception:traceback.print_exc()
