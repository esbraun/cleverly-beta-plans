from cleverly._support_rows import POINT_ROWS
for r in POINT_ROWS:
    if "in_sample" in r.key.splitting:
        print(r.id,"|",",".join(r.key.engine),r.key.dependence,sorted(r.kinds),"|",r.evidence[:2],"|",[q for q in (r.key.qualifiers or ())])
