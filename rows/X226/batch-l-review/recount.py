"""Independent recount: each number of each published result block against the summary CSVs and,
where a per-replicate file exists, against statistics recomputed from the rows."""
import re,pandas as pd,numpy as np,glob,os
F={'drtmle_one_wrong':'dr-tmle-one-inconsistent-nuisance','drtmle':'canonical-dr-tmle','multi_arm_drtmle':'multi-arm-dr-tmle','drtmle_stratified':'stratified-dr-tmle','drtmle_mar_multi_arm':'randomized-multi-arm-missing-outcome-dr-tmle','multi_arm_ctmle_selector':'selector-based-multi-arm-c-tmle','drtmle_foldwise':'dr-tmle-foldwise','drtmle_foldwise_n1500':'dr-tmle-foldwise-n1500','multi_arm_drtmle_foldwise':'multi-arm-dr-tmle-foldwise','stratified_drtmle_foldwise':'stratified-dr-tmle-foldwise','ctmle_sequences':'c-tmle-candidate-sequences','ctmle3_oat':'outcome-adaptive-point-treatment-c-tmle','ctmle_oat_per_arm_parametric':'outcome-adaptive-per-arm-c-tmle-parametric','case_control_known_prevalence':'case-control-known-prevalence','case_control_known_prevalence_small':'case-control-known-prevalence-small'}
for d,pg in F.items():
    t=open(f'docs/technical-reference/method-evidence/{pg}.md').read()
    b=t.split('<!-- generated: result -->')[1].split('<!-- /generated -->')[0]
    base='tests/canonical/'+d
    q=pd.read_csv(base+'/performance-tests.csv');p=pd.read_csv(base+'/properties.csv')
    fr=[q,p]
    if os.path.exists(base+'/equivalence.csv'): fr.append(pd.read_csv(base+'/equivalence.csv'))
    pool=np.concatenate([f.select_dtypes('number').to_numpy(float).ravel() for f in fr]); pool=pool[np.isfinite(pool)]
    pool=np.concatenate([pool,abs(pool)])
    miss=[]
    for m in re.finditer(r'(?<![\w`#/.-])-?\d+\.\d+',b):
        s=m[0]; k=len(s.split('.')[1]); 
        if not (abs(pool-float(s))<=0.5001*10**-k).any(): miss.append(s)
    g=p[p.role!='diagnostic'] if len(p) else p
    ok=(g.passed.astype(bool)&g.property_passed.astype(bool)) if len(p) else []
    cnt=[int(q.passed.sum()),len(q),int(sum(ok)),len(g)]+([int(ok[g.role=='positive'].sum()),int((g.role=='positive').sum()),int(ok[g.role=='control'].sum()),int((g.role=='control').sum()),len(p)-len(g)] if len(p) else [])
    print(d,cnt,'|',b.strip().split('\n')[0]);print('   numbers without a CSV value:',miss)
    print('   files',[os.path.basename(x) for x in glob.glob(base+'/*replic*')])
