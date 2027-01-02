import subprocess,re,ast,glob,collections,difflib
def sh(*a): return subprocess.run(["git",*a],capture_output=True,text=True).stdout
d=sh("show","2c1ede96","--","docs")
pages=collections.defaultdict(list); cur=None; buf=[]
def flush():
    global buf
    t=" ".join(" ".join(buf).split())
    if t and not t.startswith("## "): pages[cur].append(t)
    buf=[]
for l in d.splitlines():
    if l.startswith("+++ "): flush(); cur=l[6:].split("/")[-1]
    elif l.startswith("+") :
        if l[1:].strip(): buf.append(l[1:])
        else: flush()
    else: flush() if buf else None
flush()
src=""
for f in glob.glob("src/cleverly/_support*.py")+glob.glob("src/cleverly/_support_families/*.py"):
    for n in ast.walk(ast.parse(open(f).read())):
        if isinstance(n,ast.Constant) and isinstance(n.value,str): src+=" "+" ".join(n.value.split())
norm=lambda s: re.sub(r"[^a-z0-9.%-]+"," ",s.lower())
S=norm(src); nums=set(re.findall(r"\d+\.\d+",src))
P=sum(len(v) for v in pages.values()); print("pages",len(pages),"paragraphs",P,"words",sum(len(p.split()) for v in pages.values() for p in v))
near=0; w=0; ex=[]
for f,v in pages.items():
    for i,p in enumerate(v):
        for q in v[:i]:
            if difflib.SequenceMatcher(None,p.split(),q.split()).ratio()>.75: near+=1; w+=len(p.split()); ex.append((f,p[:90])); break
print("near duplicates on the same page",near,"words",w); print(*ex[:40],sep="\n")
new=[(f,p,[x for x in re.findall(r"\d+\.\d+",p) if x not in nums]) for f,v in pages.items() for p in v]
new=[x for x in new if x[2]]; print("paragraphs with numbers that the registry lacks",len(new))
for x in new: print("-",x[0],x[1][:400])
cross=collections.Counter(p for v in pages.values() for p in v); print("same paragraph on several pages",[ (c,p[:100]) for p,c in cross.most_common(8) if c>1])
