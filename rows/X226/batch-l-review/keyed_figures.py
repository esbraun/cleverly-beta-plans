"""Look up, by explicit key and without the generator, the figures the 15 result blocks quote."""
import pandas as pd
D='tests/canonical/'
P=lambda s:pd.read_csv(D+s+'/properties.csv').set_index(['property','cell'])
Q=lambda s:pd.read_csv(D+s+'/performance-tests.csv')
def pub(pg): 
    t=open(f'docs/technical-reference/method-evidence/{pg}.md').read(); return ' '.join(b.split('<!-- /generated -->')[0] for b in t.split('<!-- generated: result -->')[1:])
def chk(pg,**v):
    b=pub(pg)
    for k,x in v.items(): print(f"{pg[:42]:43s}{k:28s}{x:.4f} {'ok' if f'{x:.4f}' in b else 'MISSING'}")
p=P('drtmle_stratified').loc[('double_robustness','marginal_ate__treatment_correct')]; chk('stratified-dr-tmle',marg_bias=p.standardized_bias)
p=P('drtmle_mar_multi_arm'); a=p.loc[('interval_calibration','ate__correctly_specified')]; b=p.loc[('simultaneous_coverage','arms__simultaneous_band')]
chk('randomized-multi-arm-missing-outcome-dr-tmle',lo=a.se_ratio_ci_lower,hi=a.se_ratio_ci_upper,band=b.coverage,bl=b.coverage_ci_lower,bh=b.coverage_ci_upper)
p=P('drtmle_foldwise');q=Q('drtmle_foldwise'); a=p.loc[('fold_locality','ate__pooled')];b=p.loc[('double_robustness','ate__spline_qr')]
chk('dr-tmle-foldwise',mincov=q.coverage.min(),maxb=q.standardized_bias.abs().max(),pooled=a.coverage,sc=b.coverage,sr=b.se_ratio)
p=P('drtmle_foldwise_n1500').reset_index();q=Q('drtmle_foldwise_n1500'); chk('dr-tmle-foldwise-n1500',mincov=q.coverage.min(),maxb=q.standardized_bias.abs().max(),**{f'{r.cell}_{c}':getattr(r,c) for r in p.itertuples() for c in('standardized_bias','coverage')})
p=P('multi_arm_drtmle_foldwise').reset_index();q=Q('multi_arm_drtmle_foldwise'); chk('multi-arm-dr-tmle-foldwise',mincov=q.coverage.min(),maxb=q.standardized_bias.abs().max(),lo=q.se_ratio_ci_lower.min(),hi=q.se_ratio_ci_upper.max(),b=p.standardized_bias[0],c=p.coverage[0])
p=P('stratified_drtmle_foldwise');q=Q('stratified_drtmle_foldwise'); chk('stratified-dr-tmle-foldwise',mincov=q.coverage.min(),maxb=q.standardized_bias.abs().max(),slope=p.loc[('stratified_contraction','marginal_ate__rate_treatment_correct')].slope)
q=Q('ctmle_sequences');q=q[q.scenario=='binary_lasso'].set_index('implementation')
for i,r in q.iterrows(): chk('c-tmle-candidate-sequences',**{i+'_cov':r.coverage,i+'_lo':r.coverage_ci_lower,i+'_se':r.se_ratio})
r=P('ctmle_oat_per_arm_parametric').loc[('interval_calibration','kappa_cubic__ey0__corrected')]; chk('outcome-adaptive-per-arm-c-tmle-parametric',se=r.se_ratio,up=r.se_ratio_ci_upper)
p=P('ctmle3_oat'); print(p.loc['generated_design'].passed.to_dict())
for s,pg in (('case_control_known_prevalence','case-control-known-prevalence'),('case_control_known_prevalence_small','case-control-known-prevalence-small')):
    q=Q(s); chk(pg,c0=q.coverage.min(),c1=q.coverage.max(),s0=q.se_ratio.min(),s1=q.se_ratio.max(),b=q.standardized_bias.abs().max())
p=pd.read_csv(D+'case_control_known_prevalence/properties.csv');pos=p[p.role=='positive']
for d in('design_i_','design_ii_'):
    g=pos[pos.cell.str.startswith('case_control_'+d)]; print(d,len(g),g.passed.sum()); chk('case-control-known-prevalence',s0=g.se_ratio.min(),s1=g.se_ratio.max(),c0=g.coverage.min(),c1=g.coverage.max())
print(pos[~pos.passed][['cell','se_ratio','se_ratio_ci_upper','coverage','coverage_ci_lower','coverage_ci_upper']].to_string())
