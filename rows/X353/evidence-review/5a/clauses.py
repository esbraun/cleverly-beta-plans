from pathlib import Path
import csv,collections,re
r=Path('../scratch')
g={l.split()[1]:l.split() for l in (r/'gates.txt').read_text().splitlines()}
b=collections.defaultdict(set)
for t in csv.DictReader(open('tests/canonical/clause-bindings.csv')):
 b[t['subject']].add((t['property'],t['clause']))
print('registered, source hits, with bindings',len(g),sum(v[0]=='+' for v in g.values()),len(g.keys()&b.keys()))
print('no bindings',sorted(g.keys()-b.keys()))
out=open(r/'clauses.tsv','w',newline='',encoding='utf8')
counts=collections.Counter()
for slug,a in g.items():
 for prop,c in sorted(b.get(slug,[]) or [('-','-')]):
  print(slug,a[0],a[3],a[4],prop,c,sep='\t',file=out)
  if re.search('ltmle|hazard-|longitudinal|few-cluster|cumulative-bound|eliminated|band-t|point-survival|known-node|sequential-base|survival-node|option-markov|refuter|stochastic-categorical|long-horizon-categorical|replicate-weight-ltmle',slug) and re.search('se |ratio|power|width|rejection|calibration|coverage|variance|length|alarm|control|efficiency|gates|interval',c,re.I):
   counts[c]+=1
for c,n in counts.most_common():print(n,c)
