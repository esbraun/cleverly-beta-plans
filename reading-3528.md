VERDICT: not clear — 1 blocker, 8 major, 4 minor

Introduced by this change

- Blocker — Both commit messages, lines 3–4. Trailers name an agent and model, include an email address and link a session. Remove the address and session link and omit optional attribution before publication (guide/rules.md:78–81). The added guide lines contain no such names, private cloud identifiers, account details or personal paths.
- Major — guide/study-vm.md:23–38,48 and guide/decisions.md:12. January raises $50 to $150 but leaves a $40 stop and a $50 policy. tools/study_vm.py:13–14,147–164,176–179 checks a monthly lock and estimates $0.13 per VM-hour against a static override or $50. It neither stops machines nor expires the override. State the verified January stop, align both pages, reset all overrides at month end and leave room for delayed charges and extras.
- Major — guide/studies.md:101–116,126–128. Fastest wins outside a two-hour tie, any work neither service can run can go local, and missing rates prompt local smokes. guide/decisions.md:6–12 still lists the laptop as a peer. Update that decision and require cloud first, then eligible Spot work, Windows-only checks locally and escalation otherwise. Preserve started assignments.
- Major — guide/studies.md:109–110 and guide/study-vm.md:64–66,82–85,94–95. Twelve hours of unsplit work plus setup exceeds the hard 12-hour lifetime (tools/study_vm.py:115,181). The suggested long cloud fallback also conflicts with guide/studies.md:107–108,133–134. Require all overhead to fit or get reviewed sharding before launch.
- Major — guide/study-vm.md:126–135,176–188. The example archives one directory, while guide/studies.md:169–170 identifies R checkpoints in a Docker volume. Deletion can lose them. Require each brief to stage readable, complete volume/cache files and verify restoration on a fresh VM before the full run.
- Minor — guide/study-vm.md:89–93 and guide/studies.md:141–142. Eight is a coordination limit. tools/study_vm.py:18–28,162–164 checks one to three distinct indices per command and uses the fleet only for settlement. Count active and pending VMs across operators before each batch. No other guide retains a three-VM fleet limit.
- Minor — guide/studies.md:121–122,159–161 and guide/step-prompts.md:462–466,482 still describe local R queue entries alongside the new remote rule. Mark these as legacy only. guide/process.md:13,170 assigns queue ownership without requiring local placement. Nonblocking R agrees with guide/rules.md:57–59.

Pre-existing

- Major — guide/study-vm.md:105–106. Both four-shard commands fail because omitted indices select all four (tools/study_vm.py:23–25). Preview and launch indices 1–3, then 4, keeping the label and total fixed as in lines 92–93. Give each driver its own index.
- Major — guide/study-vm.md:67–72,143–145 versus guide/studies.md:119,150–151. A deleted VM cannot finish its shard. Changing the split or label can repeat work because tools/study_vm.py:28,58–60 deduplicates only monthly machine names. Confirm the old attempt ended, resume the verified checkpoint on equivalent hardware with unchanged index and total, and repartition only untouched runs.
- Major — guide/study-vm.md:43,100–102. Labels without a recognized row prefix only warn (tools/study_vm.py:86–99). Require a row prefix and a current main hold check in every launch brief, including retries (guide/rules.md:8,41–42 and guide/process.md:236–240).
- Major — guide/study-vm.md:112–115,165–171. The zone override comes after SSH and cleanup shows one default-zone VM. A failed connection or partial wave can leave others billed. Record actual zones before SSH, reconcile every creation on failure and verify deletion of each VM and leftover disk after backup, including budget stops.
- Minor — guide/study-vm.md:33–35. Only a recorded failed insert without a successful insert settles to zero. Missing records retain the reservation (tools/study_vm.py:31–52,176–179). Qualify the zero-cost claim.
- Minor — guide/studies.md:107,129–133,142. Eight shards and four runners have different defaults. Specify how shards map to runners and when approval is needed. Existing runner names are unchanged.

Offline checks

- tools/study_vm.py:102–108,153–155,179–183 requests deletion after 1–12 whole hours and rejects crossing a Pacific month including 15 minutes of margin. It pins a template. Spot versus regular, eight CPUs, 32 GiB, 40 GB, disk deletion, prices, quotas and external stops cannot be verified from this checkout (guide/study-vm.md:41–76,89–90).
- tools/study_vm_boot.sh:5–12 installs Git, Python environment support and uv, then signals readiness. Neither driver starts automatically. Python setup and R Docker installation are manual. The two reported builds do not establish full recovery (guide/study-vm.md:116–124,176–191).
- The full local diff was available. A separate history check triggered an unsuccessful automatic Git fetch for a missing object despite the offline instruction. No launcher or tests ran.


## Repeat at 6016e448
VERDICT: not clear — 0 blockers, 4 majors, 4 minors

### Closed
- Budget figures — `guide/decisions.md:11`, `guide/study-vm.md:23–31,49` agree on January’s exception and document manual reset. The reported-spend stop leaves no margin for late charges.
- Lifetime — `guide/studies.md:109–110`, `guide/study-vm.md:65–68,96–97` include overhead and require reviewed sharding for longer work.
- Local queue — `guide/studies.md:148–149`, `guide/step-prompts.md:464–466` restrict new local work to Windows checks and preserve started items.
- Four-shard launch — `guide/study-vm.md:107–109,125–127` uses valid batches and distinct driver indices with the same total.
- Runner defaults — `guide/studies.md:107,129–131` assigns one shard per runner, eight by default, with approval above eight.

### Open or new
- Major · Placement — `guide/studies.md:103–115,125–126` still lets Spot win on speed alone. To meet the first reading, prefer eligible cloud runners, use Spot as fallback and measure only on eligible hosts.
- Major · Shards — `guide/studies.md:117–118,132`, `guide/study-vm.md:71–74,94–95,126–129`. Examples preserve i/k, but one-machine completion conflicts with replacement and “no VM” misses runner starts. State once that any start freezes the index and split across retries. Repartition only provably untouched work, keeping k fixed for a shared split. Link recovery to that rule.
- Major · R checkpoints — `guide/study-vm.md:69–71,131–132,193–195` requires a named volume and fresh-machine resume before the full run. A successful trial can still precede an incomplete later archive. Require every snapshot to include all finished, readable volume files and verify them before deletion. State that interruption before upload loses local progress.
- Major · Holds — `guide/study-vm.md:103–104` allows other labels with a manual check. Require a recognized row prefix and current main hold check for every attempt, including retries (`tools/study_vm.py:86–99`).
- Minor · Fleet — `guide/study-vm.md:91–94` lists running and starting VMs but drops coordination. Serialize the count and batch reservation across operators, including pending requests.
- Minor · Zones — `guide/study-vm.md:115–119,170–174` covers wave cleanup but explains overrides after SSH. Record each actual zone before connecting and reconcile the wave on SSH failure too.
- Minor · Settlement — `guide/study-vm.md:34–36` remains unchanged. Specify zero only for a recorded failed insert with no success. Missing records retain the reservation (`tools/study_vm.py:31–52`).
- Minor · New preview omission — `guide/study-vm.md:102,107–109` launches index 4 without preview. Preview line 109 without `--launch` first.

### Limits
Only the first reading and requested diff were reviewed. Unchanged guide and launcher details rely on that reading. No live budget, launch or restore checks ran. Saved files are session-scoped.

Fri Jan  1 18:07:50 UTC 2027 — Fri Jan  1 18:09:33 UTC 2027
