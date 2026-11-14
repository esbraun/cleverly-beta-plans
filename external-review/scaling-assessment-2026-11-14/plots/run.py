"""Sequential, bounded subprocess runner; every attempt retained in results.jsonl."""
import os,sys,time,json,subprocess,pathlib
import psutil
root=pathlib.Path(__file__).resolve().parent
for task in sys.argv[1:]:
    if (root/'stop-after-current.flag').exists():
        print('Batch stopped between cases by coordination gate',flush=True);break
    case,n=task.split(':'); output=root/f'{case}-{n}.log'; limit_seconds=180; limit_rss=4*1024**3
    attempt=1
    while output.exists():
        attempt+=1; output=root/f'{case}-{n}-attempt{attempt}.log'
    env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',MPLCONFIGDIR='/tmp/scaling-mpl',MPLBACKEND='Agg',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',VECLIB_MAXIMUM_THREADS='1',NUMEXPR_NUM_THREADS='1')
    start=time.monotonic(); status=None; peak=0
    with output.open('w') as log:
        script=root/('compiled_candidates.py' if case=='auc_compare' else 'probe.py')
        child=subprocess.Popen(['/workspace/scaling-venv/bin/python',str(script),case,n],stdout=log,stderr=subprocess.STDOUT,env=env)
        proc=psutil.Process(child.pid)
        while child.poll() is None:
            try: peak=max(peak,proc.memory_info().rss)
            except psutil.Error:pass
            if peak>limit_rss: status='rss_guard';child.kill();break
            if time.monotonic()-start>limit_seconds:status='timeout';child.kill();break
            time.sleep(.025)
        child.wait()
    elapsed=time.monotonic()-start
    text=output.read_text(); item=None; last_checkpoint=None
    for line in text.splitlines()[::-1]:
        try:
            candidate=json.loads(line)
            if candidate.get('event') and last_checkpoint is None:last_checkpoint=candidate
            if 'case' in candidate:item=candidate;break
        except ValueError:pass
    if item is None:item={'case':case,'n':int(n),'status':status or 'subprocess_error','last_checkpoint':last_checkpoint}
    item.update(wall_seconds=elapsed,returncode=child.returncode,outer_peak_rss_bytes=peak,limit_seconds=limit_seconds,limit_rss_bytes=limit_rss,log=str(output),concurrency=('tiny smoke may overlap other families' if int(n)<=1000 else 'exclusive globally coordinated heavy token'))
    with (root/'results.jsonl').open('a') as result:result.write(json.dumps(item)+'\n')
    print(json.dumps({k:item[k] for k in ('case','n','status','wall_seconds','outer_peak_rss_bytes')}),flush=True)
