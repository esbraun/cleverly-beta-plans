# finding 9: only a pilot stream lets the request set the count
from dataclasses import replace
from unittest.mock import patch
from tests.studies import projection_methods as study,projection_methods_pilot as pl,projection_methods_properties as p
def new(budget=None,stream='property'):
    o=sorted(study.GROUPS,key=lambda g:-g.n);pilot=stream.startswith('pilot')
    return [(g.label,i,stream) for g in o for i in range(g.replicates if budget is None else budget if pilot else min(budget,g.replicates))]
only=set(study.pilot_groups());print('pilot groups',only,'sizes',{g.label:g.replicates for g in study.GROUPS})
for b,s in((None,'property'),(20,'smoke'),(2,'property'),(1,'smoke'),(3200,'pilot'),(3200,'pilot_2')):
    a,c=p.payloads(b,s),new(b,s);k=lambda v:[x for x in v if x[0] in only] if s.startswith('pilot') else v
    print(b,s,'same keys for the groups that run',k(a)==k(c),'all groups',a==c)
g=replace(study.GROUP_BY_LABEL['dr_known_4k'],label='dr_known_three_4k')
with patch.object(study,'GROUPS',(*study.GROUPS,g)):
    for f in(p.payloads,new):v=[x for x in f(10000,'pilot') if x[0]==g.label];print(f.__name__,len(v),len(set(v)))
