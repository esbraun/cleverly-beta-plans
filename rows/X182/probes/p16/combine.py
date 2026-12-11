import csv,collections,sys
st={x['line']:x for x in csv.DictReader(open('p16/static.csv'))}
tk={x['line']:x for x in csv.DictReader(open('p16_tokens_all.csv'))}
rec={x['line'] for x in csv.DictReader(open('p16/records.csv'))}
c=collections.Counter(); out=[]
for l,s in st.items():
    t=tk[l]; stated=set(s['stated'].split(';'))
    if l in rec: k='record_exact'
    elif s['status']=='strong_pass': k='static_strong'
    elif t['tokens'] and stated & set(filter(None,t['matched_codes'].split(';'))): k='runtime_tokens'
    elif s['status']=='weak_pass': k='static_weak'
    elif s['status']=='no_tokens': k='open_prose'
    else: k='open_tokens'
    c[k]+=1; out.append((l,s['section'],s['first_cell'],s['stated'],k))
print(c)
csv.writer(open('p16/combined.csv','w',newline='')).writerows([('line','section','first_cell','stated','tie')]+out)
