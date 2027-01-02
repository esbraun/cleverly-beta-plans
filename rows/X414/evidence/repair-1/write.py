from read import *
import textwrap
def save(values,notes,move=False,extras={}):
 counts=[0,0]
 dest={}
 for f in pages:
    if f=='red-cells.md':continue
    a,b,c=split(f)
    lines=[]
    for i,(g,t) in items.items():
        if g!=f or not values[i]:continue
        s=values[i]
        counts[0]+=1;counts[1]+=len(s.split())
        lines.append(textwrap.fill(s,width=95,break_long_words=False,break_on_hyphens=False) if s!=p[i] else b[pages[f].index(t)])
        dest[i]=lines[-1].splitlines()[0]
    block='\n\n'.join(lines)
    head='## Scope of the checks'
    if move:
        match=re.search('^## (?:Limits|Limitations)$',a+c,re.M)
        if match:
            whole=a+c
            end=re.search('^## ',whole[match.end():],re.M)
            k=end.start()+match.end() if end else len(whole)
            a,c=whole[:k],whole[k:]
            head=''
        else:head='## Limits'
    result=a.rstrip()+'\n\n'+((head+'\n\n' if head else '')+block+'\n\n' if block else '')+c
    for x,y in extras.get(f,[]):
        assert x in result,(f,x)
        result=result.replace(x,y)
    (D/f).write_text(result.rstrip()+'\n')
 with (folder/'paragraphs.md').open('w') as out:
    print('# Paragraph review\n\nNumbers follow the review extraction. The ledger fragment counts as one. See context.txt for page excerpts and pairs.txt for comparator counts.\n\n| ID | Page | First words | Verdict | Action or location |\n|---|---|---|---|---|',file=out)
    for i,(f,t) in items.items():
        tag,msg=notes.get(i,('true','Retain' if values.get(i)==p.get(i) else 'Clarify wording'))
        if i==323:msg='Keep ledger exception unchanged'
        if i in dest:
            doc=(D/f).read_text()
            msg+=' at line '+str(doc[:doc.index(dest[i])].count('\n')+1)
        print('|',i,'|',f,'|',' '.join(t.split()[:7]).replace('|','/').replace('`',''),'|',tag,'|',msg,'|',file=out)
 print('Before 419 14790. After',counts[0]+1,counts[1]+len(items[323][1].split()))
