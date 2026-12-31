"""Limit unqualified docs-impact worktree diffs to the affected trees."""
import subprocess
run = subprocess.run
def scoped(command, *args, **kw):
    if isinstance(command,list) and command[:2]==['git','-C'] and command[3:4]==['diff'] and '--' not in command:
        command = [*command,'--','src','docs','tests/unit','tests/studies']
    return run(command,*args,**kw)
subprocess.run=scoped
