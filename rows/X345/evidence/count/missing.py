"""Regenerate material that is available even where the checkout lacks replicate tables."""
from point import *
def include(k,p,t,desc):
    if k in ('inverse_weight_calibration_families','learner_assessment_families'):
        return p=='P' or 'M1' in desc or (' S ' in desc and ' A ' in desc)
    if k=='conditional_projection':return 'assess' in t
    if k=='ovb_limit_coverage':return 'O2' in t
    if k=='projection_evidence':return t.startswith('cde') and not t.startswith('cde_total')
    if k=='tmle_mar_arm_indexed_cvtmle':return 'continuous' in t or bool(re.search(r'y\d{2,}$',desc))
    if k in ('tmle3_cvtmle','zepid_cvtmle','cvtmle_fold'):return t=='continuous' or p=='G'
    return bool(re.search(r'y\d{2,}$',desc) or ' Z ' in ' '+desc+' ')
def inspect_mask(k,t,f):
    y=f.Y.to_numpy();a=f.A.to_numpy()
    if pd.Series(a).nunique()>10:raise ValueError('not discrete')
    if 'Z' in f and 'M1' not in f:
        return masks('tmle_cde',[t],f)
    if 'S' in f and k in ('fold_evaluated_strata','learned_rule_strata','learned_rule_ovb_limits','ovb_limit_default_level'):
        v=f.S.to_numpy()
        w=f.w.to_numpy() if 'w' in f and 'weight' in t and 'unweighted' not in t else np.ones(len(y))
        z=[y[(a==j)&(v==i)&(w>0)&np.isfinite(y)] for j in (0,1) for i in np.unique(v)]
        return min(map(len,z)),[(b,len(q)) for b,q in enumerate(z) if not len(q) or np.ptp(q)<=8*np.finfo(float).eps*np.max(abs(y))]
    if k=='inverse_weight_calibration_families' and 'S' in f:return masks('adaptive_tmle_trial',[t],f)
    return masks(k,[t],f)
def run(k,p):
    if k=='projection_evidence':
        mod=R[k].runner().cde;mod.truth=functools.cache(mod.truth)
    metadata=json.loads((D/f'{k}.{p}.json').read_text())
    descriptors={(x[0],tuple(x[1])):x[4] for x in metadata}
    for i,(keys,fit,draw,kw) in enumerate(loops(k,p)):
        for ix,(tag,own) in enumerate(groups(keys).items()):
            t='/'.join(tag)
            if not include(k,p,t,descriptors[i,tag]):continue
            path=D/f'{k}.{p}.{i}.{ix}.tsv'
            old=path.read_text().splitlines() if path.exists() else []
            if old and not path.read_bytes().endswith(b'\n'):
                old.pop();path.write_text(''.join(x+'\n' for x in old),newline='\n')
            start=int(old[-1].split('\t')[1]) if old else 0
            if start==len(own):continue
            with path.open('a',newline='\n') as out:
                for j in range(start,len(own),250):
                    hits=[];low=10**9
                    for b,key in enumerate(own[j:j+250],j):
                        f=frame(draw(key))
                        m,h=inspect_mask(k,t,f)
                        low=min(low,m)
                        if h:hits.append((b,h))
                    print(t,b+1,low,json.dumps(hits),time.process_time(),file=out,sep='\t',flush=True)
            print(k,p,tag,len(own),round(time.process_time()),flush=True)
if __name__=='__main__':
    for p in 'PG':
        for k in sys.argv[1:]:
            try:run(k,p)
            except Exception:traceback.print_exc()
