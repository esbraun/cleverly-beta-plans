from point import *
def include(k,p,tag):
    t=tag[0] if tag else ''
    if k=='replicate_weight_tmle' and p=='G' and tag[1].startswith('refit'):return False
    if k in ('known_score_att','replicate_weight_tmle','tmle3_stratified_msm'):return 'accuracy_b2' not in tag
    if k in ('tmle3','repeated_crossfit'):return p=='G' or t=='continuous'
    if k=='tmle3_msm':return p=='P'
    if k in ('default_bands','band_t_reference'):return t.startswith('cde_') or t in ('learned_weighted','point_msm')
    if k=='outcome_floor_targeting':return t.startswith('cost')
    if k=='ep_outcome_types':return t.startswith('continuous')
    if k=='working_model_few_events':return t in ('ltmle_group','cost_12','score_slope','score_spread')
    if k in ('small_sample_wald','asymmetric_wald'):return t in 'c1 c2 c3 ho_hurdle lognormal06 lognormal student identity_msm'.split()
    return False
def check(k,t,f):
    x={str(c).lower():f[c].to_numpy() for c in f}
    y=x['y']
    if 'a1' in x:
        z=[y[(x['a1']==i)&(x['a2']==i)] for i in (0,1)]
    elif k in ('default_bands','band_t_reference') and t.startswith('cde'):
        z=[y[(x['delta']==1)&(x['z']==int(t[5]))&(x['a']==i)] for i in (0,1)]
    elif k=='tmle3_stratified_msm' or t=='identity_msm':
        z=[y[(x['v']==v)&(x['a']==i)] for i in (0,1) for v in np.unique(x['v'])]
    else:
        return masks(k,[t],f)
    tol=8*np.finfo(float).eps*np.nanmax(abs(y))
    return min(map(len,z)),[(i,len(v)) for i,v in enumerate(z) if not len(v) or np.ptp(v)<=tol]
def go(k):
    if k=='working_model_few_events':
        tab=pd.read_parquet(D/'freeze'/f'{k}.G.parquet')
    for p in 'PG':
        for i,(keys,fit,draw,kw) in enumerate(loops(k,p)):
            for ix,(tag,own) in enumerate(groups(keys).items()):
                if not include(k,p,tag):continue
                t=tag[0] if tag else ''
                path=D/f'{k}.{p}.{i}.{ix}.tsv'
                old=path.read_text().splitlines() if path.exists() else []
                if old and not path.read_bytes().endswith(b'\n'):
                    old.pop();path.write_text(''.join(x+'\n' for x in old),newline='\n')
                start=int(old[-1].split('\t')[1]) if old else 0
                if start==len(own):continue
                if k=='working_model_few_events':
                    mod=R[k].runner()
                    attempt=tab[tab.cell==t+'__V__kept'].set_index('replicate').fit_attempts
                with path.open('a',newline='\n') as out:
                    for j in range(start,len(own),250):
                        hits=[];low=10**9;count=0
                        for b,key in enumerate(own[j:j+250],j):
                            for a in range(int(attempt[b]) if k=='working_model_few_events' else 1):
                                f=frame(draw(key)) if not a else mod.laws.draw(mod.CELLS[t].law,mod.sample_rng(t,b,a))
                                m,h=check(k,t,f)
                                count+=1;low=min(low,m)
                                if h:hits.append((b,a,h))
                        print('/'.join(tag),b+1,low,json.dumps(hits),time.process_time(),count,file=out,sep='\t',flush=True)
                print(k,p,tag,len(own),round(time.process_time()),flush=True)
if __name__=='__main__':
    for k in sys.argv[1:]:
        try:go(k)
        except Exception:traceback.print_exc()
