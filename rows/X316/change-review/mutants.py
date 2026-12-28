"""Remove one part of the change at a time in a private copy of src and run the row's test file."""
import subprocess,shutil,os,sys,concurrent.futures as cf
W='/home/user/x316-wt'; S='/home/user/x316-scratch/mut'
D='_design_width.py';E='longitudinal/estimator.py';U='_support.py';T='_studied_widths.py'
A=[
('mates',D,'            self.mates\n            and item.row','            True\n            and item.row'),
('row',D,'and item.row == "G14.three_arm"\n','\n'),
('kind',D,'(kind, interval) == ("wald", "wald")\n            and (t.stat','interval == "wald"\n            and (t.stat'),
('interval',D,'(kind, interval) == ("wald", "wald")\n            and (t.stat','kind == "wald"\n            and (t.stat'),
('statistic',D,'(t.statistic, t.visit, t.cause) == ("difference", 3, 0)','(t.visit, t.cause) == (3, 0)'),
('tvisit',D,'(t.statistic, t.visit, t.cause) == ("difference", 3, 0)','(t.statistic, t.cause) == ("difference", 0)'),
('tcause',D,'(t.statistic, t.visit, t.cause) == ("difference", 3, 0)','(t.statistic, t.visit) == ("difference", 3)'),
('pair',D,'and t.regimens in (("2", "0"), ("0", "2"))\n','\n'),
('drop02',D,'(("2", "0"), ("0", "2"))\n            and self','(("2", "0"),)\n            and self'),
('drop20',D,'(("2", "0"), ("0", "2"))\n            and self','(("0", "2"),)\n            and self'),
('order',D,'and self.plans == t.regimens\n','\n'),
('plan',D,'and item.plan in self.labels\n','\n'),
('cause',D,'            and item.cause is None\n            and item.role','            and item.role'),
('role',D,'            and item.role == "outcome"\n            and item.shared','            and item.shared'),
('shared',D,'            and item.shared is False\n',''),
('visit',D,'            and item.visit == 3\n',''),
('visit>=',D,'            and item.visit == 3\n','            and (item.visit or 0) >= 3\n'),
('horizon',D,'            and item.horizon == 3\n',''),
('unread',D,'            and item.unread is None\n            and not item.lower_bound\n            and isinst','            and not item.lower_bound\n            and isinst'),
('lower',D,'            and not item.lower_bound\n            and isinst','            and isinst'),
('int',D,'            and isinstance(item.columns, int)\n','            and item.columns is not None\n'),
('positive',D,'            and item.columns > 0\n',''),
('finite',D,'            and math.isfinite(item.units)\n',''),
('limits',D,'and _answers(pair, item.columns, item.units)\n            and (','and ('),
('nocap',D,'and _answers(pair, item.columns, item.units)\n','and item.units >= pair[1]*(1-_TOLERANCE)\n'),
('nomin',D,'and _answers(pair, item.columns, item.units)\n','and item.columns <= pair[0]\n'),
('notol',D,'and _answers(pair, item.columns, item.units)\n','and item.columns <= pair[0] and item.units >= pair[1]\n'),
('floor',D,'            and (item.unit != "events" or item.units >= 4 * item.columns)\n',''),
('table31',T,'(31, 348.0), "events": (31, 164.0)','(32, 348.0), "events": (31, 164.0)'),
('table31e',T,'(31, 348.0), "events": (31, 164.0)','(31, 348.0), "events": (32, 164.0)'),
('table348',T,'(31, 348.0)','(31, 347.0)'),('table164',T,'(31, 164.0)','(31, 163.0)'),
('later-node',T,'def width_limits(','LONGITUDINAL_DESIGNS = MappingProxyType({**LONGITUDINAL_DESIGNS, "G14.three_arm": tuple(__import__("dataclasses").replace(d, columns=31) if d.columns==23 else d for d in LONGITUDINAL_DESIGNS["G14.three_arm"])})\n\n\ndef width_limits('),
('sc.row',E,'self.row != "G14.three_arm" or target is None','target is None'),
('sc.tvisit',E,'target is None or target.visit != 3:','target is None:'),
('sc.two',E,'if len(set(labels)) != 2 or any(','if any('),
('sc.horizon',E,'                fit.horizon == 3\n                and fit.cause','                fit.cause'),
('sc.cause',E,'                and fit.cause is None\n',''),
('sc.units',E,'                and sorted(n.ratio.unit for n in terminal) == ["events", "plan_rows"]\n',''),
('sc.cols',E,'                and len({n.ratio.columns for n in terminal}) == 1\n',''),
('sc.nplan',E,'                    n.plan == label\n                    and n.horizon','                    n.horizon'),
('sc.nhor',E,'                    and n.horizon == 3\n                    and n.cause',' and n.cause'),
('sc.ncause',E,'                    and n.cause is None\n                    and not n.lower','                    and not n.lower'),
('sc.lower',E,'                    and not n.lower_bound\n                    and np.isf','                    and np.isf'),
('sc.finite',E,'                    and np.isfinite(n.ratio.units)\n',''),
('sc.role',E,'if node.visit == 3 and node.role == "outcome"\n','if node.visit == 3\n'),
('sc.true',E,'return G14Scope(target, plans, labels, bool(complete))','return G14Scope(target, plans, labels, True)'),
('sc.first',E,'plans = tuple(self.descriptors[k][2] for k in labels)','plans = tuple(self.descriptors[k][0] for k in labels)'),
('lab.boot',E,'support = with_width(summary.support, ratios, kind, summary.interval)','support = with_width(summary.support, ratios, kind, summary.interval, scope)'),
('lab.scope',E,'*_shown_kind(estimate), scope=scope)','*_shown_kind(estimate))'),
('replay',E,'kind, interval, support.width.scope)','kind, interval)'),
('under',U,'layer.kind, layer.interval, layer.scope)','layer.kind, layer.interval)'),
('ww.row',U,'    if record.row != "G14.three_arm":\n        scope = None\n',''),
('ww.store',U,'WidthLayer(tuple(ratios), kind, interval, scope=scope)','WidthLayer(tuple(ratios), kind, interval)'),
('ww.use',U,'open_regressions(ratios, kind, interval, scope)','open_regressions(ratios, kind, interval)'),
('text',T,'    if row == "G14.three_arm":\n','    if False:\n'),
('CONTROL',D,'            self.mates\n','            self.mates\n'),
('int-out',D,'            and isinstance(item.columns, int)\n',''),
('answers-row+ww.row',None,[(D,'and item.row == "G14.three_arm"\n','\n'),(U,'    if record.row != "G14.three_arm":\n        scope = None\n','')],None),
('cause-both',None,[(E,'                and fit.cause is None\n',''),(E,'                    and n.cause is None\n                    and not n.lower','                    and not n.lower')],None),
('horizon-both',None,[(E,'                fit.horizon == 3\n                and fit.cause','                fit.cause'),(E,'                    and n.horizon == 3\n','')],None),
('st.join',None,[('S','    _join_g14(found)\n    for shown','    for shown')],None),
('st.discard',None,[('S','                wanted.discard(G14_SOURCE[1])\n','                pass\n')],None),
('st.dup',None,[('S','    if any(key[:2] == G14_SOURCE for cells in found.values() for key in cells):\n','    if False:\n')],None),
('st.one',None,[('S','    if tuple(scored().get(G14_SOURCE, ())) != ((*shown, name),):\n','    if False:\n')],None),
('st.ids',None,[('S','    if [r["i"] for r in records] != list(range(1600)):\n','    if False:\n')],None),
('st.round',None,[('S','round(r["units"], 3)','round(r["units"], 0)')],None),
('d.cells',None,[('C','\n84,','\n84,')],None),
('d.design',None,[('G',',31,348,90',',31,347,90')],None),
]
import queue
Q=queue.Queue()
for k in range(4): Q.put(f'{S}/w{k}')
def run(m):
    r=Q.get()
    try: return one(m,r)
    finally: Q.put(r)
def one(m,r):
    n,f,a,b=m; shutil.rmtree(r+'/src',ignore_errors=True); shutil.copytree(W+'/src',r+'/src',ignore=shutil.ignore_patterns('__pycache__'))
    M={'S':'tests/studies/longitudinal_width_counts.py','C':'tests/studies/g14_cells_v1.csv','G':'tests/studies/g14_designs_v1.csv'}
    for q in M.values(): os.remove(f'{r}/{q}'); shutil.copy(f'{W}/{q}',f'{r}/{q}')
    for f,a,b in ([(f,a,b)] if f else a):
        p=f'{r}/'+(M[f] if f in M else 'src/cleverly/'+f); s=open(p).read()
        if n=='d.cells':
            import re; s=re.sub(r'(?m)^(84,\d+,0),0$',r'\1,1',s); a=b=''; open(p,'w').write(s); continue
        if s.count(a)!=1: return n,f'PATTERN x{s.count(a)} {a[:40]}'
        open(p,'w').write(s.replace(a,b))
    env=dict(os.environ,PYTHONPATH=r+'/src',PYTHONDONTWRITEBYTECODE='1',OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
    for k in ('not census','census'):
        q=subprocess.run([W+'/.venv/bin/python','-m','pytest','-q','-p','no:cacheprovider','-W','ignore','--tb=line','-rf','-k',k,'tests/unit/test_g14_width.py'],cwd=r,env=env,capture_output=True,text=True)
        if q.returncode==1: 
            l=sorted({x.split('::')[1].split('[')[0].split(' ')[0] for x in q.stdout.splitlines() if x.startswith('FAILED')})
            return n,'caught by '+','.join(l)
        if q.returncode: return n,'ERROR '+(q.stdout+q.stderr)[-300:]
    return n,'SURVIVED'
only=sys.argv[1:]
if __name__=='__main__':


    with cf.ThreadPoolExecutor(4) as x:
        for n,o in x.map(run,[m for m in A if not only or m[0] in only]): print(f'{n:12s}',o,flush=True)
