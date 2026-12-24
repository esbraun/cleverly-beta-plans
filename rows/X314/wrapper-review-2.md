Merge after fixes. 0 blockers, 0 majors, 1 minor, 0 nits.

## X314 VM wrapper repeat review

Reviewed plans `bf01c50b84ac..89ad125947eb` against the prior findings and remediation, including the affected wait and backup interfaces. Static Linux VM review only. No tests, cloud access, study runs or data access.

## Verified, no finding

- M1. The detached session leader publishes its PID and start ticks by rename before exec. The session and start time survive exec. Missing publication or contradictory identity returns 2. The one-shot directory prevents another dispatch during that interval.
- After driver death, wait_run without a done file returns 10. A surviving worker in the session keeps the snapshot running and acknowledgment permits later captures. Once the worker exits, the incomplete stamp leads to exit 11. The complete stamp pattern matches the helper's one-space indentation. Final capture still checks the stamp, keys and log before publishing a pending receipt.
- m1. A missing transfer fails before restore publishes output or start reserves dispatch. After correction, the operator lock covers restore through creation of the one-shot directory. The fixture exercises both attempts.
- No shared tests, thresholds or exemptions changed.

## Findings

### m2 minor. The fixture misses the successful terminal path

`rows/X314/test_shard.sh:58,63,122-125`. The double rejects every final capture and the driver only writes an incomplete stamp. A regression that always classifies a quiescent session as stopped would pass this fixture and prevent finished backups. Add a separate synthetic completed run with a canonical complete line, require `--final` in its capture double, and assert exit 10 with a pending finished receipt. Also make the double reject that final capture once and check exit 12 with no pending receipt before retrying.

## Remediation

m2. The Linux fixture now starts a separate synthetic driver in a fresh home with a canonical complete stamp line. Its capture double requires `--final` and rejects the first attempt. The fixture checks exit 12 and absence of a pending receipt, then checks exit 10, the finished status and the pending receipt after retry. Git Bash syntax validation passed. Linux execution remains pending.
