"""replay2.py OUT DESIGN J SIZE FIRST LAST [FAMILY]: registered fits, every declared estimate, library rule."""
import sys,os,warnings; warnings.simplefilter("ignore")
import pandas as pd
from tests.studies import few_cluster_longitudinal_designs as S
from cleverly.inference.influence import bound_hides
law=S.law; out,dn,J,size,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],int(sys.argv[5]),int(sys.argv[6]); only=sys.argv[7:] 
d=law.DESIGNS_BY_NAME[dn]; tr=S.estimand_truths(dn); rows=[]; bad=0
for rep in range(a,b):
    fr=law.draw(d,J,size,S.draw_seed(dn,size,J,rep,S.PROPERTY_STREAM),latent="scaled")
    for fit in S.fits_of(d,J):
        if S.mechanism_of(fit)!="estimated" or (only and S.family_of(fit) not in only): continue
        try: r,drop=S.fit_draw(d,fr,J,S.family_of(fit),"estimated")
        except Exception as e: bad+=1; continue
        clip={(f.regimen.label,f.cause,f.horizon):r._max_truncated(f)[0] for f in r.fits.values()}
        for m in S.estimands(dn):
            if m.regimen in drop or m.versus in drop: continue
            e=r.estimates.get(m.name); e=S.compose(r,m) if e is None else e
            q=S.readings(e,J)[S.floor.REFERENCE_ARM]
            c=max(clip[(l,m.cause,m.horizon)] for l in (m.regimen,m.versus) if l)
            half=q.critical*float(e.plugin_std_error)
            rows.append(dict(design=dn,J=J,size=size,family=S.family_of(fit),kind=m.kind,name=m.name,composed=m.composed,i=rep,R=e.bound_ratio,reach=e.omission_reach,clip=c,status=str(e.inference),new=int(e.inference=="truncated_cumulative_plugin" and c<=.05),cov=int(abs(e.psi-tr[m.name])<=half)))
os.makedirs(out,exist_ok=True); pd.DataFrame(rows).to_parquet(f"{out}/{dn}_{J}_{size}_{a}{''.join(only)}.parquet"); print(dn,J,size,"refused",bad,flush=True)
