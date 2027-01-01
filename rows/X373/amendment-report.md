# X373 — Rev 2

**Verdict — Ready for a second reading before implementation.** The plan is 227 lines, down from 384. No Google run is needed. No label work, library edits, commit or push.

- **B1** The stub showed visible 1 and hidden 4. Require the outer setter.
- **B2** First use turned 1 into 4. Initialize before the native snapshot.
- **B3** Base serial exit left (4,1) and fresh (1,1). Restore the default after each setter.
- **Major 1** Each single removal failed its own witness. The wheel script adds the missing real checks.
- **Major 2** Lazy first fit saw 4,1,1,1,1. Preimport gave all 1 twice.
- **Minor 1** Removed the adapter and observer from the design. Unknown pools are shared.
- **Minor 2** Set the unloaded timing gate at 2%. Report loaded costs separately.
- **Minor 3** Specified corrections to both module docstrings and the runtime guide.

## Rule in five sentences

Serialize transitions and admit completed torch at the next limited entry, including nested entries. Read the caller first and sample the default on a fresh helper before native writes. Apply native limits, set torch even at visible equality and have the helper restore the default. On exit restore torch and the default before native pools, skipping writes for unchanged covered requests. Outside first calls can inherit the temporary default, and numeric restoration cannot recover implicit MKL following or an unknown prior mismatch.

## Reviewer and limits

Run probes/real.py on base and build, probes/wheel.py on build with CPU torch and MKL, then probes/wheel.py BASE_ROOT BUILD_ROOT and the ordered tests in section 4. Real measurements come from the review. I could not check real MKL, training bits, wheel timing, native fork safety or other platforms. The stub fork passed with a Python multithreaded-fork warning. The timing dry run used base twice and a dummy import. No missing study file blocked the inventory. Raw draws were outside the scan.

## Commands and last results

- Start, date -u — Fri Jan  1 18:21:48 UTC 2027
- Sites — github.com for the two repositories and the Python package index and its file service for locked packages.
- git clone --filter=blob:none --no-checkout for each repository, sparse-checkout set --no-cone, checkout --detach, rev-parse HEAD — ab7b9df6ae9d323ca24831803b1a2ad1e06a211b and c0033762af8be4a051284bddd2967cfa9b2ed17f
- uv sync --project tmle --python 3.13 --locked --extra dev --no-install-project — 116 installed. Checked cleverly.__file__ against the checkout, torch absent.
- python breakfix.py — nested (3,2), failed entry left one block and default 1.
- python probes/amend.py — intact (1,4,4), hidden (4,4,4), first (1,6,4), default (1,4,1).
- python dry.py — both exit orders and five threaded comparisons passed, seed 4 ATE −.26969343.
- python timing/wheel.py tmle tmle — both modes completed, no gate inference.
- python studies.py on a scratch copy — 253 registrations, 421129 properties.
- python -m pytest -q -n 0 -p no:cacheprovider tmle/tests/unit/test_thread_limit.py — 11 passed, 5 skipped for one-thread pools.
- git diff --check -- rows/X373 — clean.
- End, date -u — Fri Jan  1 18:30:58 UTC 2027

