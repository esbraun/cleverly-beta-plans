import os, sys, psutil, runpy, threading, time
p=psutil.Process()
def cap():
    while True:
        if p.memory_info().rss >= 685*1024*1024:
            print("stopped at 685 MiB",flush=True)
            os._exit(87)
        time.sleep(0.06)
threading.Thread(target=cap,daemon=True).start()
sys.argv[0]="mypy"
runpy.run_module("mypy",run_name="__main__")
