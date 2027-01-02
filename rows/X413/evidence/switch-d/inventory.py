"""List the edited lines in the resulting tree."""
import subprocess,re
diff=subprocess.check_output(['git','-C','tmle','diff','-U0'],text=True)
for section in diff.split('diff --git ')[1:]:
    path=section.split(' b/',1)[1].splitlines()[0]
    spans=[]
    for n,size in re.findall(r'^@@ .*?\+(\d+)(?:,(\d+))? @@',section,re.M):
        count=int(size or '1')
        spans.append(n if count==1 else n+'-'+str(int(n)+count-1) if count else 'after '+n)
    print(path+':'+', '.join(spans))
