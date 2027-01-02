from read import *
def scan(v):
 s='\n'.join(v.values())
 clean=re.sub(r'`[^`]+`|\[[^\]]+\]\([^)]+\)','',s)
 print(sorted(set(re.findall(r"[\w/.-]*_[\w/.-]*|\w+=[^ ]*|\b[A-Z][a-z]+[A-Z]\w*|\w+\[.+?\]",clean))))
 for i,t in v.items():
    if re.search(r'\([^()]*\. [A-Z][^()]*\)|\b[A-Z]\w+_\w+|i\.i\.d\. [A-Z]|\b[TXF]\d+',re.sub(r'`[^`]+`','',t)):print(i,t[:75])
