import sys
old=open('/tmp/claude-0/sar_old.md').read().split('\n')
new=open('/tmp/claude-0/wt-a3/docs/technical-reference/scope-and-refusals.md').read().split('\n')
nums=[123,174,197,199,202,204,285,287,288,291,319,348,377,489,490,491,519,581,583,850,875,876,972,994,1037,1130,1131,1145,1284]
import difflib
for n in nums:
    o=old[n-1]
    best=max(range(len(new)),key=lambda i:difflib.SequenceMatcher(None,o[:300],new[i][:300]).quick_ratio())
    r=difflib.SequenceMatcher(None,o,new[best]).ratio()
    print(n,'->',best+1,round(r,3),'SAME' if o==new[best] else 'CHANGED')
