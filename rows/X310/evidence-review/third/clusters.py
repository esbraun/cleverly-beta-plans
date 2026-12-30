import numpy as np,pandas as pd,pyarrow.parquet as pq,pyarrow.compute as pc
from pathlib import Path
import collections,traceback,contextlib
from tests.studies import few_cluster_floor_tmle as p,few_cluster_floor_ltmle as l
from cleverly.learners import crossfit
def check(study):
    root=Path('tests/canonical')/study.__name__.split('.')[-1]
    t=pd.read_csv(root/'properties.csv')
    print(root,len(t))
    count=collections.Counter()
    lost={}
    if (root/'property-failure-accounting.csv').exists():
        acc=pd.read_csv(root/'property-failure-accounting.csv')
        lost={(x.property,x.cell):x.reason for x in acc.itertuples() if not x.gate_passed}
    for row in t.itertuples():
        if row.property=='few_cluster_candidate':
            passed,joint=True,row.coverage_gain_ci_lower>=-.03
        elif row.property=='few_cluster_candidate_pooled':
            passed=joint=row.coverage_gain_ci_lower>-.01
        else:
            if row.role=='positive':passed=row.coverage_ci_lower>=.90 and row.bias_equivalent
            elif row.role=='control':passed=row.paired_se_ratio_ci_upper<.80 and row.paired_positive_se_ratio_ci_upper<=1.20
            else:passed=True
            joint=passed
        if (row.property,row.cell) in lost:
            joint=False
            if row.property!='few_cluster_candidate' or lost[row.property,row.cell]=='bound exceeded':passed=False
        if passed!=row.passed or joint!=row.property_passed:print('mismatch',row.cell,passed,joint,row.passed,row.property_passed)
        count[row.property,passed==row.passed,joint==row.property_passed]+=1
    print(count)
    cases={}
    for row in t.itertuples():
        if row.property!='few_cluster_reference' or row.role!='positive':continue
        fit,law,j,arm=row.cell.split('__')
        j=int(j[1:])
        k=study.folds(fit,j) if study is p else study.folds(j)
        if 1<k<5: cases[row.cell]=(fit,law,j,k)
    print('affected',len(cases),collections.Counter((a,k) for a,_,_,k in cases.values()))
    seen=collections.defaultdict(lambda:np.zeros(3))
    sample={}
    for file in root.glob('property-replicates*.parquet'):
        for b in pq.ParquetFile(file).iter_batches(32768,columns=['property','cell','replicate','estimate','std_error','covered','withheld'],use_threads=False):
            z=b.filter(pc.and_(pc.equal(b['property'],'few_cluster_reference'),pc.is_in(b['cell'],value_set=__import__('pyarrow').array(list(cases)))))
            if not z.num_rows:continue
            df=z.to_pandas(use_threads=False)
            for key,g in df.groupby('cell'):
                seen[key]+=(len(g),g.covered.fillna(0).sum(),g.withheld.sum())
                for v in g[g.replicate==0].itertuples():sample[key]=v
    print('rows',sum(seen.values()))
    for key,(n,c,w) in seen.items():
        row=t[(t.cell==key)&(t.property=='few_cluster_reference')].iloc[0]
        if n!=row.replicates or w!=row.withheld_draws or abs(c/row.requested_draws-row.all_draw_coverage)>1e-10:print('check',key,n,c,w,row.replicates,row.withheld_draws,row.all_draw_coverage)
    tested=set()
    for name,(fit,law,j,k) in cases.items():
        if (fit,k) in tested or name not in sample:continue
        tested.add((fit,k))
        data=study.draw(law,j,study.draw_seed(law,j,0))
        args=(fit,study._frame(fit,law,j,0,data,'property'),j) if study is p else (data[0],j)
        func=study.point_result if study is p else study.fit_estimate
        try:func.__wrapped__(*args)
        except Exception as e:why=str(e)[:72]
        else:why='allowed'
        try:
            value=func(*args)
            if study is p:value=value[study.TARGET]
            from unittest.mock import patch
            with patch.object(crossfit,'refuse_few_folds',lambda *a,**k:None),patch.object(crossfit,'few_folds',lambda f:False):
                raw=func.__wrapped__(*args)
                if study is p:raw=raw[study.TARGET]
            assert raw.psi==value.psi and raw.supplies_inference==value.supplies_inference and (not value.supplies_inference or raw.std_error==value.std_error)
            row=sample[name]
            print(name,k,why,'diff',value.psi-row.estimate,value.std_error-row.std_error if value.supplies_inference else 'withheld')
        except Exception as e:print(name,k,why,str(e)[:100])
        assert crossfit.MIN_SINGLE_SPLIT_FOLDS==5
with Path(__file__).with_suffix('.txt').open('w',encoding='utf8',newline='\n',buffering=1) as out,contextlib.redirect_stdout(out):
 for study in [l,p]:
    try:check(study)
    except Exception:traceback.print_exc(file=out)
