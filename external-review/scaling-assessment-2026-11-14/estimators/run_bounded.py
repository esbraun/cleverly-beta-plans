"""Fresh process benchmark driver. Stdout JSON rows; logs stored beside results."""
import argparse, json, os, pathlib, signal, subprocess, sys, time

ROOT = pathlib.Path(__file__).resolve().parent

def run(case, n, seconds, rss_mib=5120, extra=()):
    tag = f'{case}-{n}-' + str(time.time_ns())
    outpath, errpath = ROOT / (tag+'.stdout'), ROOT / (tag+'.stderr')
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1', PYTHONPATH='/workspace/cleverly-tmle/src',
               OMP_NUM_THREADS='1', OPENBLAS_NUM_THREADS='1', MKL_NUM_THREADS='1',
               VECLIB_MAXIMUM_THREADS='1', NUMEXPR_NUM_THREADS='1', MPLBACKEND='Agg', MPLCONFIGDIR='/tmp/scaling-mpl')
    cmd = [sys.executable, str(ROOT/'probe.py'), '--case', case, '--n', str(n), *extra]
    started = time.perf_counter(); peak = 0; status='completed'
    with outpath.open('w') as out, errpath.open('w') as err:
        p = subprocess.Popen(cmd, stdout=out, stderr=err, env=env, start_new_session=True)
        while p.poll() is None:
            try:
                stat = pathlib.Path(f'/proc/{p.pid}/status').read_text()
                vals = dict(line.split(':',1) for line in stat.splitlines() if ':' in line)
                peak = max(peak, int(vals.get('VmHWM','0 kB').split()[0]), int(vals.get('VmRSS','0 kB').split()[0]))
            except (FileNotFoundError, ProcessLookupError):
                pass
            elapsed = time.perf_counter()-started
            if peak > rss_mib*1024 or elapsed > seconds:
                status = 'rss_guard' if peak > rss_mib*1024 else 'timeout'
                try: os.killpg(p.pid, signal.SIGKILL)
                except ProcessLookupError: pass
                p.wait(); break
            time.sleep(.05)
    record = dict(case=case, n=n, status=status if p.returncode==0 or status!='completed' else 'error',
                  returncode=p.returncode, wall_process_s=time.perf_counter()-started,
                  peak_rss_polled_mib=peak/1024, timeout_s=seconds, rss_limit_mib=rss_mib,
                  stdout=outpath.name, stderr=errpath.name, concurrency='one heavy benchmark at a time')
    try:
        payload = json.loads(outpath.read_text().strip().splitlines()[-1])
        if 'operation_s' in payload:
            record['operation']=payload
            if payload.get('metadata',{}).get('guarded'): record['status']='allocation_guard'
        else: record['last_event']=payload
    except (ValueError,IndexError):
        record['stdout_tail'] = outpath.read_text()[-1000:]
    if p.returncode:
        record['stderr_tail'] = errpath.read_text()[-2500:]
    return record

if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--case',required=True); a.add_argument('--n',type=int,required=True)
    a.add_argument('--seconds',type=float,default=120); a.add_argument('--rss-mib',type=int,default=5120)
    args, extra=a.parse_known_args()
    result=run(args.case,args.n,args.seconds,args.rss_mib,extra)
    with (ROOT/'results.jsonl').open('a') as f: f.write(json.dumps(result)+'\n')
    print(json.dumps(result), flush=True)
