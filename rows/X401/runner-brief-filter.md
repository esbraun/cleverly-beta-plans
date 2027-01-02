# T1 paired filter

Place: Google

Use the locked Python 3.13 environment. Run evidence/build/filter.py with the row's probes present.
For each of BASE 3433b5da and the patched tree put that tree's src and root on PYTHONPATH.
Set one numerical thread. From one output directory run ten independent jobs per tree,
each with a distinct integer i from 0 through 9. Use the tree labels base and build.

```sh
python "$script" "$i" > "$tree-$i.json"
python "$script" compare
```

Run compare once after all jobs succeed. Shard i takes the original unregistered both.panel
indices 200+i through 3199 by tens. No registered study or replacement draws.
Stop on missing results or mismatch. Expect the same 105 exposed panels, BASE showing
105 differences with 29 covering and the build showing zero affected intervals for either
term. Centers, variances and diagnostic limits must agree. Do not count withholding as
coverage. A failure reopens the implementation. This conditional check establishes no
marginal coverage claim. Smoke bypasses selection on three separate fixture keys.
