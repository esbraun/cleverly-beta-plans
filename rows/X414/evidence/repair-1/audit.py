from read import *
def words(s):return set(re.findall(r"[a-z0-9_]+",s.lower()))-set("the for in a of with is on to an at and was it of from as that by or are study".split())
with (folder/'context.txt').open('w') as out,(folder/'pairs.txt').open('w') as eq:
 for f,v in pages.items():
    if f=='red-cells.md':continue
    a,b,c=split(f)
    ss=studies(f)
    print(f,','.join(ss),file=eq)
    for s in ss:
        file=C/s/'equivalence.csv'
        if not file.exists():print(s,'absent',file=eq);continue
        rows=list(csv.DictReader(file.open()))
        print(s,len(rows),collections.Counter(r.get('passed') for r in rows),','.join(dict.fromkeys(r.get('scenario','') for r in rows))[:220],file=eq)
    chunks=[(m.start(),m.group().strip()) for m in re.finditer(r'(?:^[|].*$|^(?![|#\n]).+(?:\n(?![|#\n]).+)*)',a+c,re.M)]
    chunks=[(n,t,words(t)) for n,t in chunks]
    for i,(g,t) in items.items():
        if f!=g:continue
        w=words(t)
        n,u,_=max(chunks,key=lambda x:len(x[2]&w)/((len(x[2])+10)**.35))
        print(i,(a+c).count('\n',0,n)+1,' '.join(u.split())[:350],file=out)
