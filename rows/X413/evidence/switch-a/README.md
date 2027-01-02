# Switch checks

Use the locked environment, one numerical thread, and the selected tree's src and root on PYTHONPATH. All scripts read a single tree per process. Resolve filenames relative to this evidence directory, except for library test paths. Use a noninteractive plot backend.

- examples.py and tables.py produced the original examples.txt and tables.txt on BASE. The five failures are in five.txt. checks.sh lists the pytest batches. Run a batch inside its checkout with bash.
- sweep.py 0 19 on BASE and the switch produced the NUM lines in base-numbers.txt and head-numbers.txt. Compare with cmp.
- replay.py base and replay.py tmle produced base.json and tmle.json in their respective environments. Run replay.py check base.json tmle.json for result.txt. The comparison reports raw differences before removing the exact retired BCa sentence. The five controls mutate one field at a time on a temporary copy.
- audit.py 0 1 produced complete.txt. The first pass inspected 253 kinds. Its findings included old refusal wording and cluster counts whose line breaks defeated the literal check. audit.py 0 1 fixed produced fixed.txt after the wording and whitespace repairs. results.py complete.txt fixed.txt calls.txt combines the seven replacements and checks that their numeric hashes and verdict lists did not move. combined.txt is the result. READ captures lexical matches, including theory cautions. COUNTED means the population condition has the quantitative explanation.
- calls.py 0 1 complete.txt uses a single smoke draw per population with an independent seed for each kind. calls.txt records each returned type. detail.py isolates the marginal refusal. bounds.py compares the whole-population and conditional bounds. The recorded differences in bounds.txt are off the fitted bound.
- candidates.sh generated candidates.txt in the library root. This is the broad search before the test cut. changed.txt is the scope of the library patch. first-repairs.txt and other-repairs.txt list previously failing node IDs run separately on BASE. test-results.txt records last lines, including intermediate failures.
- docchecks.py exercises seven revised helper examples. Run verify_docstrings.py from the library checkout while the first local step 7 object is available. It excludes docstrings and allows only the one in-sample warning edit. Both checks have matching .txt logs.

## Third text revision

- Run audit_v3.py 0 1 for complete-v3.txt, then calls.py 0 1 complete-v3.txt for calls-v3.txt. Run results.py complete-v3.txt replacements-v3.txt calls-v3.txt for combined-v3.txt. The replacement file is intentionally empty.
- Run replay.py tmle for tmle-v3.json, then replay.py check base.json tmle-v3.json for result-v3.txt.
- Run probe6.py for probe6.txt and replay_probe.py for replay_probe.txt. Run mixed.py on each checkout for mixed-base.txt and mixed.txt. It simulates the guard in memory only.
- checks-v3.sh lists selected pytest commands, including intermediate reruns. See test-results-v3.txt for batch endings and paired-fold.txt for the unchanged failure. Set E to this evidence directory.
