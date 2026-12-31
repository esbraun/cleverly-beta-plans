"""python cells.py beside exposure.py. All mapped rows, including untested controls."""
from exposure import registered, profile, csv, Path
from collections import Counter

with Path('cells.csv').open('w',newline='') as h:
    out=csv.writer(h,lineterminator='\n')
    out.writerow('study table scenario_or_cell estimand_or_property role n R source smoke'.split())
    count=Counter()
    for s in registered():
        d=Path(s.artifacts)
        for kind,name in [('primary','summary.csv'),('property','properties.csv')]:
            with (d/name).open(encoding='utf-8-sig',newline='') as f:
                for r in csv.DictReader(f):
                    x=profile(d.name,kind,r)
                    if not x: continue
                    k=r.get('cell',r.get('scenario',''))
                    fitted=(d.name,kind,k) in {
                        ('known_mechanism_drtmle','primary','guard_qg'),
                        ('drtmle_one_wrong','primary','q_wrong_g_known'),
                        ('drtmle_foldwise','property','ate__spline_qr')}
                    out.writerow([s.slug,kind,k,r.get('estimand',r.get('property','')),
                                  r.get('role',''),r['n'],r['replicates'],x[0],int(fitted)])
                    count[s.slug,fitted]+=1
    print(count)
