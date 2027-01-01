"""Offline checks for placement and aggregate VM reservations."""
from pathlib import Path
from subprocess import CompletedProcess
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
import json
import subprocess

import study_vm
from study_vm import CAP, RATE, TIMING_RATE, check_hold, main, reserve, settle, wave


class StudyVMTest(unittest.TestCase):
    def test_waves_keep_driver_indices(self):
        a = wave("row-a", 6, [1, 2, 3])
        b = wave("row-a", 6, [4, 5, 6])
        self.assertEqual(a + b, [f"study-row-a-s{i}-of-6" for i in range(1, 7)])
        self.assertEqual(wave("row-b", 1, None), ["study-row-b-s1-of-1"])

    def test_bad_wave(self):
        for indices in (None, [], [1, 1], [0], [7], [1, 2, 3, 4]):
            with self.subTest(indices=indices), self.assertRaises(ValueError):
                wave("row", 6, indices)
        with self.assertRaises(ValueError):
            wave("../x", 2, None)

    def test_budget_is_for_whole_wave(self):
        names = wave("row", 3, None)
        full = int(CAP / RATE)
        old = {"previous": {"p": full}, "current": {"other": full - 36}}
        new, left = reserve(old, "current", names, 12)
        self.assertTrue(0 <= left < RATE)
        self.assertEqual(new["previous"], old["previous"])
        self.assertEqual(old["current"], {"other": full - 36})
        with self.assertRaisesRegex(ValueError, "Ask Eric"):
            reserve({"current": {"other": full - 35}}, "current", names, 12)

    def test_timing_vm_is_one_on_demand_machine_at_its_own_price(self):
        name, = wave("x1-a", 1, None, timing=True)
        self.assertEqual(name, "study-timing-x1-a-s1-of-1")
        for run, shards, timing in (("x1-a", 2, True), ("timing-x1", 1, False)):
            with self.assertRaises(ValueError):
                wave(run, shards, None, timing)
        new, left = reserve({"current": {"spot": 10}}, "current", [name], 24)
        self.assertAlmostEqual(left, CAP - 10 * RATE - 24 * TIMING_RATE)
        _, after = reserve(new, "current", ["later"], 1)
        self.assertAlmostEqual(after, left - RATE)
        for names, hours in (([name], 25), ([name, "spot-2"], 13)):
            with self.assertRaisesRegex(ValueError, "whole hours"):
                reserve({}, "current", names, hours)
        fits = int((CAP - 24 * TIMING_RATE) / RATE)
        reserve({"current": {"spot": fits}}, "current", [name], 24)
        with self.assertRaisesRegex(ValueError, "Ask Eric"):
            reserve({"current": {"spot": fits + 1}}, "current", [name], 24)

    def test_explicit_switches_only(self):
        for label, switch in (("timing", "--launch"), ("row", "--t"), ("row", "--la"),
                              ("row", "--hou=24")):
            argv = ["study_vm", label, "--hours", "24" if switch != "--la" else "3", switch]
            if switch in ("--t", "--hou=24"):
                argv.append("--launch")
            with (self.subTest(argv=argv), patch("sys.argv", argv), patch("sys.stderr"),
                  patch("study_vm.period", return_value="month") as period, patch("study_vm.check_hold"),
                  patch("subprocess.run") as cloud, patch("pathlib.Path.is_file", return_value=False)):
                with self.assertRaises((ValueError, SystemExit)):
                    main()
                period.assert_not_called()
                cloud.assert_not_called()

    def test_ambiguous_history_keeps_reservation(self):
        name, = wave("row", 1, None, timing=True)
        entries = {name: 24}

        def event(kind, day, hour, instance):
            return dict(operationType=kind, targetLink=f"x/instances/{name}", status="DONE",
                        insertTime=f"{day}T{hour}:00:00-08:00", targetId=instance)

        start = event("insert", "2027-01-01", "22", "2")
        end = event("delete", "2027-01-01", "23", "2")
        old = event("delete", "2026-12-31", "23", "1")
        self.assertEqual(settle(entries, [end, start], set(), "2027-01"), {name: 1})
        self.assertEqual(settle(entries, [start, end], set(), "2027-02"), entries)
        for ops in ([old, start], [start, dict(old, targetId="2")],
                    [start, dict(end, targetId="1")], [start, dict(start, targetId="1"), end],
                    [start, dict(end, endTime=start["insertTime"])],
                    [dict(start, endTime="2027-01-01T23:30:00-08:00"), end],
                    [start, dict(end, targetId=None)], [dict(start, status="RUNNING"), end]):
            with self.subTest(ops=ops):
                self.assertEqual(settle(entries, ops, set()), entries)

    def test_no_negative_ledger_credit(self):
        with self.assertRaises(ValueError):
            reserve({"month": {"study-timing-row-s1-of-1": -23}}, "month", ["spot"], 1)

    def test_timing_cannot_use_spot_price(self):
        timing = wave("row", 1, None, timing=True)
        spot = wave("timing2", 1, None)
        self.assertEqual(spot, ["study-timing2-s1-of-1"])
        booked, left = reserve({}, "month", timing, 24)
        self.assertAlmostEqual(left, 39.92)
        self.assertAlmostEqual(reserve(booked, "month", spot, 12)[1], 38.36)
        with self.assertRaises(ValueError):
            reserve({}, "month", spot, 13)
        with patch("study_vm.TIMING_RATE", RATE):
            for ledger, names in (({}, timing), (booked, spot)):
                with self.subTest(names=names), self.assertRaises(ValueError):
                    reserve(ledger, "month", names, 12)

    def test_settle_charges_run_time(self):
        def op(kind, name, hour, **extra):
            return dict(operationType=kind, targetLink=f"x/instances/{name}", status="DONE", targetId=name,
                        insertTime=f"2026-12-01T{hour:02}:00:00-08:00", **extra)

        ops = [op("insert", "done", 1), op("delete", "done", 3), op("insert", "up", 1),
               op("insert", "refused", 1, error={"errors": []}),
               op("insert", "spot", 1), op("compute.instances.preempted", "spot", 2),
               op("insert", "failed-delete", 1), op("delete", "failed-delete", 2, error={"errors": []})]
        entries = {"done": 7, "spot": 7, "up": 7, "refused": 7, "failed-delete": 7, "no-record": 7}
        got = settle(entries, ops, {"up"})
        self.assertEqual(got, {"done": 2, "spot": 1, "up": 7, "refused": 0, "failed-delete": 7, "no-record": 7})
        self.assertEqual(settle(got, ops, {"up"}), got)
        self.assertEqual(settle(got, [], {"up"}), got)

    def test_no_duplicate_or_unbounded_launch(self):
        for hours in (0, 13):
            with self.assertRaises(ValueError):
                reserve({}, "current", ["a"], hours)
        with self.assertRaises(ValueError):
            reserve({"current": {"a": 1}}, "current", ["a", "b"], 1)

    def test_a_held_row_is_refused_before_any_cloud_call(self):
        head = "---\ntitle: T\nstatus: s\n{}owner: o\nnext: n\n---\n\n## Log\n\n- 2026-12-24: hold: old text\n"
        with patch("builtins.print"):
            with patch("study_vm.row_file", return_value=head.format("hold: replan first\n")) as read:
                with self.assertRaisesRegex(SystemExit, "X315 is on hold: replan first"):
                    check_hold("x315-qualify-a")
                read.assert_called_once_with("X315")
                check_hold("row-a")
            for text in (head.format(""), head.format("hold:\n"), None):
                with patch("study_vm.row_file", return_value=text):
                    check_hold("x315-qualify-a")
            with (patch("study_vm.row_file", return_value=head.format("hold: wait\n")), patch("subprocess.run") as run,
                  patch("sys.argv", ["study_vm", "x315-a", "--hours", "3"]), patch("study_vm.period", return_value="month")):
                with self.assertRaises(SystemExit):
                    main()
                run.assert_not_called()

    def test_the_hold_is_read_from_plans_main(self):
        def git(where, *args):
            subprocess.run(["git", "-C", str(where), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                           check=True, capture_output=True)

        with TemporaryDirectory() as tmp:
            origin, clone = Path(tmp) / "origin", Path(tmp) / "clone"
            for name in ("rows/X1", "tools"):
                (origin / name).mkdir(parents=True)
            (origin / "rows/X1/row.md").write_text("old", encoding="utf-8")
            (origin / "tools/study_vm.py").write_text("", encoding="utf-8")
            git(tmp, "init", "-q", "-b", "main", str(origin))
            git(origin, "add", ".")
            git(origin, "commit", "-qm", "a")
            git(tmp, "clone", "-q", str(origin), str(clone))
            (origin / "rows/X1/row.md").write_text("new", encoding="utf-8")
            git(origin, "commit", "-qam", "b")
            with patch.object(study_vm, "__file__", str(clone / "tools/study_vm.py")):
                self.assertEqual(study_vm.row_file("X1"), "new")
                self.assertIsNone(study_vm.row_file("X2"))
                git(clone, "remote", "set-url", "origin", str(Path(tmp) / "gone"))
                with self.assertRaisesRegex(SystemExit, "Cannot read plans main"):
                    study_vm.row_file("X1")

    def test_cli_fails_closed(self):
        refused = ("no-timing-template", "swapped", "swapped-timing")
        for scenario in ("blocked", "preview", "race", "late-lock", "launch", "timing", *refused):
            with self.subTest(scenario=scenario):
                self.check_cli(scenario)

    def check_cli(self, scenario):
        calls, timing = [], scenario in ("timing", "no-timing-template", "swapped-timing")

        def fake(cmd, **kwargs):
            args = cmd[4:]
            calls.append(args)
            out = ""
            code = 0
            if args[:2] == ["storage", "ls"]:
                out = "ctrl/reservations.json"
                if scenario == "blocked" or (scenario == "late-lock" and len(calls) > 1):
                    out += "\nctrl/blocked-month"
            elif args[:2] == ["compute", "instance-templates"]:
                spot = {"id": "123", "properties": {"scheduling": {"provisioningModel": "SPOT", "preemptible": True}}}
                regular = {"id": "456", "properties": {"scheduling": {"provisioningModel": "STANDARD"}}}
                out = json.dumps({"vm": spot, "vm-timing": regular}[args[3]])
            elif args[:2] == ["storage", "objects"]:
                out = "27"
            elif args[:2] == ["storage", "cat"]:
                self.assertEqual(args[2], "ctrl/reservations.json#27")
                out = "{}"
            elif args[:2] == ["storage", "cp"]:
                self.assertIn("--if-generation-match=27", args)
                self.assertEqual(sum(json.loads(Path(args[2]).read_text())["month"].values()), 24 if timing else 6)
                code = int(scenario == "race")
            elif args[:3] == ["compute", "operations", "list"]:
                self.assertIn("targetId", args[-1])
                out = "[]"
            elif args[:3] == ["compute", "instances", "list"]:
                out = ""
            elif args[:3] == ["compute", "instances", "create"]:
                self.assertEqual([a for a in args[3:] if not a.startswith("-")],
                                 wave("row", 1, None, True) if timing else wave("row", 2, None))
                self.assertIn(f"--max-run-duration={24 if timing else 3}h", args)
                for flag in ("--provisioning-model=STANDARD", "--maintenance-policy=MIGRATE", "--threads-per-core=1"):
                    self.assertEqual(flag in args, timing)
                self.assertIn("--source-instance-template=" + ("vm-timing" if timing else "vm"), args)
                self.assertIn("--instance-termination-action=DELETE", args)
            else:
                self.fail(args)
            return CompletedProcess(cmd, code, out, "")

        argv = ["study_vm", "row", "--hours", "3", "--shards", "2"]
        if timing:
            argv = ["study_vm", "row", "--hours", "24", "--timing"]
        if scenario != "preview":
            argv.append("--launch")
        with TemporaryDirectory() as tmp:
            path = Path(tmp) / "config"
            pairs = [("vm", "123"), ("vm-timing", "456")]
            if scenario.startswith("swapped"):
                pairs.reverse()
            config = dict(configuration="test", project="example", zone="zone", controls="ctrl", artifacts="out",
                          template=pairs[0][0], template_id=pairs[0][1])
            if scenario != "no-timing-template":
                config |= dict(timing_template=pairs[1][0], timing_template_id=pairs[1][1])
            path.write_text(json.dumps(config))
            with (patch.dict("os.environ", TMLE_VM_SETTINGS=str(path)), patch("sys.argv", argv),
                  patch("study_vm.period", return_value="month"), patch("shutil.which", return_value="cli"),
                  patch("subprocess.run", side_effect=fake), patch("builtins.print") as printed):
                if scenario in ("blocked", "late-lock", "race", "no-timing-template", "swapped", "swapped-timing"):
                    with self.assertRaises(SystemExit):
                        main()
                else:
                    main()
                    price = "$10.08" if timing else "$0.78"
                    self.assertIn(price, printed.call_args_list[1].args[0])
        self.assertEqual(any(a[:2] == ["storage", "cp"] for a in calls),
                         scenario not in ("blocked", "preview", "no-timing-template", "swapped", "swapped-timing"))
        self.assertEqual(any(a[:3] == ["compute", "instances", "create"] for a in calls), scenario in ("launch", "timing"))
