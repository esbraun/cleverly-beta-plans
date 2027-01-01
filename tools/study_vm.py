"""Plan or launch one wave of study VMs. See guide/study-vm.md. Never prints settings."""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
from zoneinfo import ZoneInfo

CAP = 50  # USD a month of estimated real spend. Raise it (private `cap_usd`) only on Eric's own yes.
RATE = 0.13  # USD per VM-hour, all in, with headroom over the Spot c3d-standard-8 price.
TIMING_RATE = 0.42  # The same for an on-demand c3d-standard-8 (listed at USD 0.363, 2027-01-01).
TIMING = "study-timing-"  # Names of on-demand VMs start with this, so the ledger prices them right.
SETTINGS = Path.home() / ".config" / "tmle-studies" / "settings.json"


def rate(name):
    return TIMING_RATE if name.startswith(TIMING) else RATE


def wave(run, shards, indices, timing=False):
    if not re.fullmatch(r"[a-z][a-z0-9-]{0,29}", run):
        raise ValueError("Use a short lowercase run label starting with a letter")
    if run.startswith("timing-"):
        raise ValueError("Use --timing instead of a label that starts with timing-")
    if timing and shards != 1:
        raise ValueError("A timing run is one VM")
    if not 1 <= shards <= 999:
        raise ValueError("Invalid shard count")
    selected = list(range(1, shards + 1)) if indices is None else indices
    if not 1 <= len(selected) <= 3 or len(set(selected)) != len(selected):
        raise ValueError("Select one to three distinct shard indices for this wave")
    if not all(1 <= i <= shards for i in selected):
        raise ValueError("Shard index out of range")
    return [f"{TIMING if timing else 'study-'}{run}-s{i}-of-{shards}" for i in selected]


def settle(entries, operations, existing):
    """Replace the reserved hours of finished VMs with the hours they ran."""
    started, ended, failed = {}, {}, set()
    for op in operations:
        name = op["targetLink"].rsplit("/", 1)[-1]
        when = datetime.fromisoformat(op["insertTime"])
        kind = op["operationType"].lower()
        if kind == "insert" and op.get("error"):
            failed.add(name)
        elif kind == "insert":
            started[name] = when
        elif (kind == "delete" or "preempted" in kind) and op.get("status") == "DONE" and not op.get("error"):
            ended[name] = max(ended.get(name, when), datetime.fromisoformat(op.get("endTime", op["insertTime"])))
    result = dict(entries)
    for name in entries:
        if name in existing:
            continue
        if name in started and name in ended:
            result[name] = round((ended[name] - started[name]).total_seconds() / 3600, 2)
        elif name in failed and name not in started:
            result[name] = 0
    return result


def reserve(ledger, month, names, hours, cap=CAP):
    limit = 24 if all(name.startswith(TIMING) for name in names) else 12
    if not 1 <= hours <= limit:
        raise ValueError(f"Reserve 1 to {limit} whole hours")
    entries = ledger.get(month, {})
    if any(name in entries for name in names):
        raise ValueError("Already reserved. Check partial launches before any recovery")
    total = sum(h * rate(name) for name, h in entries.items()) + sum(hours * rate(name) for name in names)
    if total > cap:
        raise ValueError(f"Estimated month spend would be ${total:.2f}, over the ${cap} cap. "
                         "Ask Eric before spending more")
    return {**ledger, month: {**entries, **dict.fromkeys(names, hours)}}, cap - total


def row_file(row):
    """``rows/<row>/row.md`` on plans main as it is now, or None when the row is not open."""
    def git(*args):
        return subprocess.run(["git", "-C", str(Path(__file__).resolve().parent), *args],
                              capture_output=True, text=True, encoding="utf-8", errors="replace")

    if git("fetch", "--quiet", "origin", "main").returncode:
        raise SystemExit("Cannot read plans main to check for a hold. Do not launch")
    path = f"rows/{row}/row.md"
    listed = git("ls-tree", "--full-tree", "--name-only", "FETCH_HEAD", path)
    if not listed.returncode and not listed.stdout.strip():
        return None
    shown = git("show", "FETCH_HEAD:" + path)
    if shown.returncode:
        raise SystemExit("Cannot read the row on plans main to check for a hold. Do not launch")
    return shown.stdout


def check_hold(run):
    """Refuse a run whose row has a ``hold:`` line on plans main (guide/process.md, "Holds")."""
    match = re.match(r"([xf])(\d+)(?![a-z0-9])", run)
    if not match:
        print("The label does not start with a row ID, so no hold was checked. Read the row's row.md on main")
        return
    row = match[1].upper() + match[2]
    text = row_file(row)
    if text is None:
        print(f"{row} is not an open row, so it has no hold")
        return
    held = re.search(r"^hold:[ \t]*(\S.*)$", text.split("\n---", 1)[0], re.M)
    if held:
        raise SystemExit(f"{row} is on hold: {held[1]}. Do not launch")


def period(hours):
    now = datetime.now(timezone.utc)
    pacific = ZoneInfo("America/Los_Angeles")
    month = now.astimezone(pacific).strftime("%Y-%m")
    end = now + timedelta(hours=hours, minutes=15)
    if end.astimezone(pacific).strftime("%Y-%m") != month:
        raise ValueError("Wait for next month's allowance or shorten the wave")
    return month


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run")
    parser.add_argument("--hours", required=True, type=int, choices=range(1, 25))
    parser.add_argument("--shards", type=int, default=1)
    parser.add_argument("--indices", nargs="+", type=int)
    parser.add_argument("--zone", help="another zone of the configured region, when Spot capacity is out")
    parser.add_argument("--timing", action="store_true",
                        help="one on-demand VM with whole cores, up to 24 hours, for a run that times CPU work")
    parser.add_argument("--launch", action="store_true", help="reserve hours and create VMs")
    args = parser.parse_args()
    names = wave(args.run, args.shards, args.indices, args.timing)
    month = period(args.hours)
    check_hold(args.run)
    path = Path(os.environ.get("TMLE_VM_SETTINGS", SETTINGS))
    if not path.is_file():
        raise SystemExit("No private settings. Route to a configured operator per guide/study-vm.md")
    cfg = json.loads(path.read_text(encoding="utf-8-sig"))
    cli = shutil.which("gcloud.cmd" if os.name == "nt" else "gcloud")
    if not cli:
        raise SystemExit("Google Cloud CLI unavailable")
    zone = args.zone or cfg["zone"]
    if zone.rsplit("-", 1)[0] != cfg["zone"].rsplit("-", 1)[0]:
        raise SystemExit("Use a zone in the configured region, next to the buckets")

    def cloud(*args):
        cmd = [cli, "--quiet", "--configuration=" + cfg["configuration"],
               "--project=" + cfg["project"], *args]
        result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if result.returncode:
            # Provider output can contain account identifiers. Keep it out of public logs.
            raise SystemExit(f"Failed at {' '.join(args[:2])}. Inspect privately before retrying")
        return result.stdout.strip()

    control = cfg["controls"]
    ledger = control + "/reservations.json"

    def check():
        objects = cloud("storage", "ls", control + "/").splitlines()
        if ledger not in objects or control + "/blocked-" + month in objects or period(args.hours) != month:
            raise SystemExit("Budget lock or control state unavailable. Do not launch")

    check()
    template = cloud("compute", "instance-templates", "describe", cfg["template"], "--format=value(id)")
    if template != cfg["template_id"]:
        raise SystemExit("Template changed. Recheck the cost and runtime limits")
    generation = cloud("storage", "objects", "describe", ledger, "--format=value(generation)")
    if not generation.isdigit():
        raise SystemExit("Missing reservation generation")
    old = json.loads(cloud("storage", "cat", ledger + "#" + generation))
    operations = json.loads(cloud("compute", "operations", "list", "--filter=targetLink~/instances/study-",
                                  "--format=json(operationType,targetLink,insertTime,endTime,status,error)") or "[]")
    existing = set(cloud("compute", "instances", "list", "--format=value(name)").split())
    old[month] = settle(old.get(month, {}), operations, existing)
    new, left = reserve(old, month, names, args.hours, cfg.get("cap_usd", CAP))
    print(f"{month} Pacific | {len(names) * args.hours} VM-hours, up to ${sum(args.hours * rate(n) for n in names):.2f} | "
          f"${left:.2f} left this month after this wave")
    for name in names:
        print(name)
    if not args.launch:
        print("Preview only")
        return
    with tempfile.TemporaryDirectory() as tmp:
        local = Path(tmp) / "reservations.json"
        local.write_text(json.dumps(new), encoding="utf-8")
        # Only one simultaneous update to this generation can succeed.
        cloud("storage", "cp", str(local), ledger, "--if-generation-match=" + generation)
        print("Hours reserved. Inspect the fleet before retrying any failed launch.", flush=True)
        check()
        cloud("compute", "instances", "create", *names, "--zone=" + zone,
              "--source-instance-template=" + cfg["template"],
              f"--max-run-duration={args.hours}h", "--instance-termination-action=DELETE",
              *(["--provisioning-model=STANDARD", "--maintenance-policy=MIGRATE", "--threads-per-core=1"]
                if args.timing else []),
              "--metadata=enable-oslogin=TRUE,block-project-ssh-keys=TRUE,study-artifacts=" + cfg["artifacts"],
              "--metadata-from-file=startup-script=" + str(Path(__file__).with_name("study_vm_boot.sh")))
    print("Created. Verify each boot marker before starting the declared commands.")


if __name__ == "__main__":
    try:
        main()
    except ValueError as error:
        raise SystemExit(str(error)) from None
