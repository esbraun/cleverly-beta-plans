from schema import *
import numpy as np, warnings,re,ast
from scipy.stats import beta,t,norm
warnings.filterwarnings('ignore',category=pd.errors.Pandas4Warning)
def audit(z):
    cols='cell role passed property_passed clusters requested_draws replicates failed_replicates shown_draws withheld_draws withheld_by_trigger shown_coverage all_draw_coverage all_draw_ci_lower all_draw_ci_upper bias bias_ci_lower bias_ci_upper empirical_se bias_equivalent se_ratio_ci_upper paired_se_ratio_ci_upper paired_positive_se_ratio_ci_upper'.split()
    s=read(z,'properties',cols)
    assert s.cell.is_unique and (s.passed==s.property_passed).all()
    def arm(role):
        v=s[s.role==role].copy()
        return v.set_index(v.cell.str.rsplit('__',n=1).str[0])
    p,q=arm('positive'),arm('control')
    q=q.loc[p.index]
    assert len(q)==len(p)==22680
    a=read(z,'property-failure-accounting')
    bad=a[~a.gate_passed].drop_duplicates('cell')
    print(z,'bad',bad.reason.value_counts().to_dict(),bad.cell.str.rsplit('__',n=1).str[0].nunique(), 'bad passing',s[s.cell.isin(bad.cell)].passed.sum())
    print('lost',read(z,'property-failures').message.str[:41].value_counts().to_dict())
    print('timing',read(z,'property-timing').groupby(lambda i:True).cpu_seconds.sum()/3600)
    timing=read(z,'property-timing')
    print(timing.law.nunique(),timing.query("option=='projection_log_ratio'").cpu_seconds.sum()/3600)
    print('totals',p.passed.sum(),q.passed.sum(),(~p.passed).sum()+(~q.passed).sum())
    m=pd.read_parquet(z/'property-moments.parquet',use_threads=False)
    m=m.groupby('cell').sum().loc[p.index]
    h=m.hits__t_reference
    low=beta.ppf(.005,h,8001-h)
    high=beta.ppf(.995,h+1,8000-h)
    N=m.nb
    mu=m.be1/N
    sd=((m.be2-N*mu**2)/(N-1))**.5
    half=t.ppf(.995,N-1)*sd/N**.5
    for v,w in [(m.present,p.replicates),(m.shown__t_reference,p.shown_draws),(m.withheld,p.withheld_draws),(h/8000,p.all_draw_coverage),(h/p.shown_draws,p.shown_coverage),(low,p.all_draw_ci_lower),(high,p.all_draw_ci_upper),(mu,p.bias),(mu-half,p.bias_ci_lower),(mu+half,p.bias_ci_upper),(sd,p.empirical_se)]:
        if not np.allclose(v,w,equal_nan=True,atol=1e-12,rtol=1e-10):print('mismatch',getattr(w,'name',''),sum(~np.isclose(v,w,equal_nan=True)))
    bias=(mu.abs()+half<.25*sd)&(m.nonfinite==0)
    print('gates differ',sum(((low>=.9)&bias&~p.cell.isin(bad.cell))!=p.passed),sum(((m.nq>=2)&(q.paired_se_ratio_ci_upper<.8)&(q.paired_positive_se_ratio_ci_upper<=1.2)&~q.cell.isin(bad.cell))!=q.passed))
    n=m.np
    def central(prefix):
        x,y,z,w=[m[prefix+str(i)]/n for i in range(1,5)]
        return x,y-x*x,(w-4*x*z+6*x*x*y-3*x**4)/(y-x*x)**2
    _,_,k=central('pd')
    x,v,e=central('pe')
    u=m.ps1/n
    cv=(m.pse2-2*x*m.pse1)/n+x*x*u-u*v
    var=m.ps2/n/u**2-1+(e-1)/4-cv/u/v
    end=u/(v*n/(n-1))**.5*np.exp(norm.ppf(.995)*(var/n)**.5)
    nq=m.nq
    i,c=m.qi1/nq,m.qc1/nq
    ctl=i/c*np.exp(norm.ppf(.995)*(m.qi2/i**2+m.qc2/c**2-2*m.qic/i/c)**.5/nq)
    print('heavy',(k>20).sum(),'heavy small',((k>20)&(p.clusters<=10)).sum())
    for r,saved,cut in [(end,p.se_ratio_ci_upper,1.2),(ctl,q.paired_se_ratio_ci_upper,.8)]:
        gap=(r-saved).abs()
        exc=(gap>.005)&(k<=20)
        print('exc',exc.sum(),gap[exc].max(),e[exc].min(),e[exc].max(),sum((r[exc]<=cut)!=(saved[exc]<=cut)),p[exc].clusters.value_counts().to_dict(),p[exc].index.str.split('-').str[1].value_counts().to_dict(),p[exc].index[0])
        if cut==1.2:exceptions=set(p[exc].index)
    rp=p[p.index.str.contains('projection_log_ratio')].copy()
    assert len(rp)==504
    rp['family']=np.where(rp.index.str.contains('stacked'),'tmle_stacked','tmle_in_sample')
    rp['known']=rp.index.str.contains('known')
    rp['slope']=rp.index.str.contains('W1')
    rp['law']=rp.index.str.split('__').str[1]
    up=rp[rp.clusters>=np.where(rp.family=='tmle_stacked',10,9)]
    red=rp[~rp.passed]
    print('red',len(red),red.groupby(['clusters','family','known','slope']).size().to_dict())
    print('red shown',red.shown_coverage.min(),red.shown_coverage.max(),'all',red.all_draw_coverage.min(),red.all_draw_coverage.max(),'low max',red.all_draw_ci_lower.max(),'bias fail',sum(~red.bias_equivalent),'bad',red.cell.isin(bad.cell).sum())
    print('at entry',len(up),sum(~up.passed),up.all_draw_ci_lower.min(),up.all_draw_ci_lower.idxmin(),'max withheld',rp.query('clusters>=9').withheld_draws.max()/8000)
    print(rp.query('known and slope and clusters in [9,10,15]').groupby(['family','clusters']).all_draw_coverage.mean().to_dict())
    print('withheld',rp.groupby('known').withheld_draws.sum().to_dict(),red.withheld_by_trigger.head().tolist())
    print('red designs',red[['law','clusters']].drop_duplicates().values.tolist())
    pilot=read(z,'pilot-clause-one').query("kind=='log_crr_projection' and licensed")
    for f,g in rp.groupby('family'):
        ctl=q.loc[g.index]
        licensed=g.law.isin(pilot[pilot.family==f].law)&~g.slope
        fail=(~g.passed)|ctl.cell.isin(bad.cell)|(ctl.paired_positive_se_ratio_ci_upper>1.2)|(licensed&(ctl.paired_se_ratio_ci_upper>=.8))|(m.loc[g.index].nq<2)
        print(f,'reds',sum(~g.passed),sum(~ctl.passed),'binding',g[fail].clusters.max(),g[fail&(g.clusters==g[fail].clusters.max())].index.tolist()[:3])
    return exceptions
if __name__=='__main__':
    x=audit(b);y=audit(d)
    print('exceptions removed, added',len(x-y),len(y-x),list(x-y)[:2],list(y-x)[:2])
