# X385 replay: stopped on a driver stop, 2026-12-31 05:24 UTC

Plans 974c68013e44e1b7802a36148b27d2cc87aaee78, base edd7cb45c590c772503660c31868caca9dd77a6e, CPython 3.13.7, Linux, 4 cores.
Finished: 1 of 114 shards (few-cluster-cross-fitted-ltmle-0, run and check passed).
Stopped: learned-rule-fold-covariance-0, screen stage (rule injected), draw index 23, cell exceptional / ey_learned_rule[learned rule].
The three other running shards then ended with 'review hold' on the STOP file. 110 shards were never started.
Budget ledger sum(n): 113.22 CPU-seconds. Nothing was rerun, removed or changed.

## longitudinal-incremental-0.log
```
base/src/cleverly/__init__.py
Traceback (most recent call last):
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 211, in <module>
    main()
    ~~~~^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 201, in main
    execute(s, action == "screen", budget)
    ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 140, in execute
    n = worker.run(
        s["study"], int(s["start"]), int(s["end"]), on, db, tick=budget.tick
    )
  File "/home/user/x385run/plans/rows/X385/replay/worker.py", line 69, in run
    tick()
    ~~~~^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 84, in tick
    raise RuntimeError("review hold")
RuntimeError: review hold
Traceback (most recent call last):
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 211, in <module>
    main()
    ~~~~^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 196, in main
    subprocess.run([sys.executable, __file__, stage, *args], check=True)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/root/.local/share/uv/python/cpython-3.13.7-linux-x86_64-gnu/lib/python3.13/subprocess.py", line 577, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['/home/user/x385run/env/bin/python', '/home/user/x385run/plans/rows/X385/replay/replay.py', 'screen', 'longitudinal-incremental', '0']' returned non-zero exit status 1.
```

## learned-regimen-fold-covariance-0.log
```
base/src/cleverly/__init__.py
Traceback (most recent call last):
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 211, in <module>
    main()
    ~~~~^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 201, in main
    execute(s, action == "screen", budget)
    ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 140, in execute
    n = worker.run(
        s["study"], int(s["start"]), int(s["end"]), on, db, tick=budget.tick
    )
  File "/home/user/x385run/plans/rows/X385/replay/worker.py", line 69, in run
    tick()
    ~~~~^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 84, in tick
    raise RuntimeError("review hold")
RuntimeError: review hold
Traceback (most recent call last):
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 211, in <module>
    main()
    ~~~~^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 196, in main
    subprocess.run([sys.executable, __file__, stage, *args], check=True)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/root/.local/share/uv/python/cpython-3.13.7-linux-x86_64-gnu/lib/python3.13/subprocess.py", line 577, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['/home/user/x385run/env/bin/python', '/home/user/x385run/plans/rows/X385/replay/replay.py', 'screen', 'learned-regimen-fold-covariance', '0']' returned non-zero exit status 1.
```

## learned-rule-fold-covariance-0.log
```
base/src/cleverly/__init__.py
Traceback (most recent call last):
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 211, in <module>
    main()
    ~~~~^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 201, in main
    execute(s, action == "screen", budget)
    ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 140, in execute
    n = worker.run(
        s["study"], int(s["start"]), int(s["end"]), on, db, tick=budget.tick
    )
  File "/home/user/x385run/plans/rows/X385/replay/worker.py", line 178, in run
    raise RuntimeError((identity, record["stop"]))
RuntimeError: ('["learned-rule-fold-covariance", true, 23, [["exceptional", "ey_learned_rule[learned rule]"]]]', 'RuntimeError a non-finite estimate or standard error (rule L4): ParameterEstimate(ey_learned_rule[learned rule]=0.550 (no interval), experimental, one-sided rule)')
<sys>:0: ResourceWarning: unclosed database in <sqlite3.Connection object at 0x7f9938029b70>
Traceback (most recent call last):
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 211, in <module>
    main()
    ~~~~^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 196, in main
    subprocess.run([sys.executable, __file__, stage, *args], check=True)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/root/.local/share/uv/python/cpython-3.13.7-linux-x86_64-gnu/lib/python3.13/subprocess.py", line 577, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['/home/user/x385run/env/bin/python', '/home/user/x385run/plans/rows/X385/replay/replay.py', 'screen', 'learned-rule-fold-covariance', '0']' returned non-zero exit status 1.
```

## learned-rule-optimal-regret-0.log
```
base/src/cleverly/__init__.py
Traceback (most recent call last):
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 211, in <module>
    main()
    ~~~~^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 201, in main
    execute(s, action == "screen", budget)
    ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 140, in execute
    n = worker.run(
        s["study"], int(s["start"]), int(s["end"]), on, db, tick=budget.tick
    )
  File "/home/user/x385run/plans/rows/X385/replay/worker.py", line 69, in run
    tick()
    ~~~~^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 84, in tick
    raise RuntimeError("review hold")
RuntimeError: review hold
Traceback (most recent call last):
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 211, in <module>
    main()
    ~~~~^^
  File "/home/user/x385run/plans/rows/X385/replay/replay.py", line 196, in main
    subprocess.run([sys.executable, __file__, stage, *args], check=True)
    ~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/root/.local/share/uv/python/cpython-3.13.7-linux-x86_64-gnu/lib/python3.13/subprocess.py", line 577, in run
    raise CalledProcessError(retcode, process.args,
                             output=stdout, stderr=stderr)
subprocess.CalledProcessError: Command '['/home/user/x385run/env/bin/python', '/home/user/x385run/plans/rows/X385/replay/replay.py', 'screen', 'learned-rule-optimal-regret', '0']' returned non-zero exit status 1.
```

## Scheduler log
```
2026-12-31 05:24:09 start longitudinal-incremental-0 pid 8841 expected_h 26.146
2026-12-31 05:24:09 start learned-regimen-fold-covariance-0 pid 8842 expected_h 8.518
2026-12-31 05:24:09 start learned-rule-fold-covariance-0 pid 8843 expected_h 3.606
2026-12-31 05:24:09 start learned-rule-optimal-regret-0 pid 8844 expected_h 2.579
2026-12-31 05:24:39 end learned-regimen-fold-covariance-0 rc 1
2026-12-31 05:24:39 end learned-rule-fold-covariance-0 rc 1
2026-12-31 05:24:39 end learned-rule-optimal-regret-0 rc 1
2026-12-31 05:24:49 end longitudinal-incremental-0 rc 1
2026-12-31 05:24:49 finished; failed ['learned-regimen-fold-covariance-0', 'learned-rule-fold-covariance-0', 'learned-rule-optimal-regret-0', 'longitudinal-incremental-0'] undispatched 110 STOP True
```
