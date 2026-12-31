# X408: brief for the final run

**One run, on one machine, by a session that does nothing else.** You draw the reserved seed 40827031. It can be drawn once. Read this whole page first. You make no decision about the method and change no file.

1. In both clones fetch what the run needs: `git fetch origin main` in cleverly-beta-plans, then `git checkout --detach origin/main`; `git fetch origin claude/project-thread-a6sggz` in cleverly-tmle.
2. `rows/X408/final-run.sh check /tmp/x408` builds the folders and the environment and makes every launch check. It draws nothing. If it stops, repair only the machine (network, disk, a missing tool), delete `/tmp/x408`, run `git worktree prune` in both clones and repeat. Any other stop: write the message to the row's thread and end.
3. `rows/X408/final-run.sh dev /tmp/x408 > /tmp/x408-dev.log 2>&1`, about 4 minutes, development seeds. The last line must be a summary with every `worst` at 0. If not, stop and report.
4. Claim the run: `mkdir /mnt/project-files/codex-goal/x408/final`. **If the folder exists, somebody has started the run. Stop and report.**
5. `nohup rows/X408/final-run.sh final /tmp/x408 > /tmp/x408-final.log 2>&1 &`, 20 to 60 minutes. Stay in the turn until it ends and wait in calls of at most 9 minutes. A cloud machine can restart when the session sits idle.
6. **Never start it a second time**, also not after an error, a stop or a restart of the machine. Whatever happened, go to step 7.
7. `tar czf /mnt/project-files/codex-goal/x408/final/single.tgz -C /tmp/x408/scratch single`, copy `/tmp/x408-final.log`, `/tmp/x408-dev.log` and, if it exists, `single/summary.json` beside it, and write `sha256sum` of the tar file to `SHA256`.
8. Write one file to `/mnt/project-files/codex-goal/results/` as its README says, named `<time>-X408-final-run.md`: finished or stopped, the last ten lines of the log, the path of the folder. No verdict. Then one line to the row's thread.

A stop by a failed comparison ends the row's test. A stop by the machine (killed process, full disk, changed processor) is reported as it is. The row's thread decides what it means under [plan section 4](plan.md).

Scratch: `/tmp/x408`, `/tmp/x408-*.log`. Delete them after step 8, with `git worktree prune` in both clones.
