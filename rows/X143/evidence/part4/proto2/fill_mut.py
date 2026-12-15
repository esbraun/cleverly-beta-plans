import re,sys
plan=open('plan-part4.md').read()
out=open('proto2/mutations2.out').read().splitlines()
vals={}
for l in out:
    t=l.split()
    if len(t)==6 and re.match(r'[\d.]+e[+-]\d+',t[1]): vals[t[0]]=t[1:]
def fmt(s):
    v=float(s)
    if v>=1: return f"{v:.1f}"
    if v>=0.1: return f"{v:.2f}"
    if v>=0.01: return f"{v:.2g}"
    return f"{v:.1e}".replace("e-0","e-")
label={'none':'None','drop rho':'drop-rho','drop V_kp':'drop-Vkp','V_kk of the wrong fold':'wrong-fold-V',
'drop the theta curvature':'drop-theta-curvature','drop the own-fold t':'drop-own-t','meat on rows, not units':'rows-not-units',
'no strata centring, theta':'no-strata-centring','no strata centring, p and nu':'no-strata-centring-nu','drop the e term':'e-term',
'drop alpha_pp V_pp':'alpha-pp','drop alpha_p^2 V_pp':'alpha-p-sq','drop the b_p cross term':'b-p-cross',
'drop the penalty in the bracket':'pen-bracket',"2 g' Omega g once":'gog-once','sign of Q_{nu p}':'q-nup-sign',
'penalty dropped from J_k':'penalty-out-of-J','drop the last short block':'drop-last-block',"main's M - Pi reinstated":'with-minus-Pi'}
lines=plan.split('\n'); n=0
for i,l in enumerate(lines):
    if not l.startswith('  | '): continue
    cells=l[4:].rstrip().removesuffix('|').rstrip().split(' | ')
    cells=[c.rstrip(' |') if k==len(cells)-1 else c for k,c in enumerate(cells)]
    if len(cells)!=7: continue
    name=cells[0].strip('*')
    if name not in label: continue
    v=vals[label[name]]
    new=[]
    for j,s in enumerate(v):
        old=cells[1+j]; bold=old.startswith('**')
        f=fmt(s); new.append(f"**{f}**" if bold else f)
    cells[1:6]=new
    lines[i]='  | '+' | '.join(cells)+' |'; n+=1
open('plan-part4.md','w').write('\n'.join(lines))
print(n)
