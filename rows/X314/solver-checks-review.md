# X314 solver checks operations review

Reviewed [solver-checks.md](solver-checks.md) at plans `5a6c81e88e6f` against library `dca3edab1cd` by inspection only. No checks, data access or cloud operations. The hold stays in force. This review covers targeted verification only and gives no study or launch clearance.

**One should-fix before dispatch.** At lines 42–48 the fresh inputs repository fetches with `--filter=blob:none` from a one-off URL. Matching FETCH_HEAD proves the commit arrived. The three subsequent reads still need the omitted blobs and depend on Git retaining a usable remote for lazy retrieval. A setup failure here consumes a reservation before any checks run. Use the named origin pattern from [forecast VM setup](forecast-brief.md#vm) and [the earlier shard review](shard-ops-review.md). Keep the exact FETCH_HEAD comparison and require each extracted file to be nonempty. This is a portability risk, untested on the VM.

```bash
git -C inputs remote add origin https://github.com/esbraun/cleverly-beta-plans.git
git -C inputs fetch -q --filter=blob:none --depth 1 origin "$PLANS"
```

The four source paths, five direct tests and 23 related tests exist at the library pin. The nine-file LF count matches the direct scope. The locked developer environments provide the requested tools. The lifecycle fixture uses a temporary home and doubles for the driver, Git and transport. Keep the forecast polling cutoff before any output handling. Completion requires the marker and stage log review. The two-hour estimate is unmeasured.

The written assignment, fresh main hold checks before both starts, private fleet and spend checks, single attempt, ownership check before deletion and final disk inventory are appropriate. No study checkpoint, data input, forecast or results push belongs in this job. Require the stated independent clearance and clean reviews before dispatch.

## Remediation

| Finding | Fix |
| --- | --- |
| Setup | Fetch the plans pin through named origin. Keep FETCH_HEAD verification and require all three files to be nonempty and match their blob IDs. |
