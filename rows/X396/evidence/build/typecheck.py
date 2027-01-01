import os,sys,threading,time,psutil
def guard():
    proc=psutil.Process()
    while True:
        if proc.memory_info().rss>700*2**20:
            print("mypy at memory limit",flush=True)
            os._exit(100)
        time.sleep(.2)
threading.Thread(target=guard,daemon=True).start()
from mypy import api
out,err,rc=api.run(["--cache-dir","../tmp/mypy",*sys.argv[1:]])
print(out,err)
sys.exit(rc)
