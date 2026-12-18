"""Offline checks. Pass --desktop to exercise the local vault and GUI with a unique dummy item."""
import json
from pathlib import Path
import tempfile
import subprocess
import sys
import unittest
from unittest.mock import patch, Mock
import uuid

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import checklists as c
import install

c.configure('1234', '1')

desktop = "--desktop" in sys.argv
if desktop:
    sys.argv.remove("--desktop")

TASK = {"task_id": "t"}
GROUP = dict(TASK, checklist_id="c")
ITEM = dict(GROUP, item_id="i")
RECORD = {"id": "t", "team_id": c.WORKSPACE, "name": "Test", "checklists": [
    {"id": "c", "items": [{"id": "i", "resolved": False, "assignee": {"id": 1, "email": "hidden"}},
                           {"id": "j", "parent": "i"}]}]}


class Tools(unittest.TestCase):
    def setUp(self):
        for name, result in [("request", RECORD), ("load", ("1", "dummy")), ("confirm", False)]:
            mock = patch.object(c, name, return_value=result)
            setattr(self, name, mock.start())
            self.addCleanup(mock.stop)

    def test_reads_and_writes(self):
        self.assertNotIn("hidden", json.dumps(c.run("list_checklists", TASK)))
        self.confirm.return_value = True
        operations = [
            ("create_checklist", TASK, {"name": "One"}, "POST", "task/t/checklist"),
            ("edit_checklist", GROUP, {"position": 0, "name": "Two"}, "PUT", "checklist/c"),
            ("create_checklist_item", GROUP, {"name": "Test", "assignee": "2"}, "POST", "checklist/c/checklist_item"),
            ("edit_checklist_item", ITEM, {"resolved": True, "assignee": "3"}, "PUT", "checklist/c/checklist_item/i"),
            ("edit_checklist_item", ITEM, {"resolved": False, "assignee": None, "parent": None}, "PUT", "checklist/c/checklist_item/i"),
            ("edit_checklist_item", dict(ITEM, item_id="j"), {"parent": "i"}, "PUT", "checklist/c/checklist_item/j"),
            ("delete_checklist_item", ITEM, {}, "DELETE", "checklist/c/checklist_item/i"),
            ("delete_checklist", GROUP, {}, "DELETE", "checklist/c")]
        for name, target, body, method, path in operations:
            self.request.reset_mock()
            self.assertTrue(c.run(name, dict(target, **body))["success"])
            expected = dict(body, assignee=2) if name == "create_checklist_item" else body or None
            self.assertEqual(self.request.call_count, 2)
            self.request.assert_called_with("dummy", method, path, expected)
        self.assertEqual(self.confirm.call_count, 2)

    def deny(self, name, args):
        self.request.reset_mock()
        with self.assertRaises(c.Failure):
            c.run(name, args)
        self.assertTrue(all(a.args[1] == "GET" for a in self.request.call_args_list))

    def test_scope(self):
        self.deny("delete_checklist_item", ITEM)
        self.deny("delete_checklist", GROUP)
        self.confirm.side_effect = RuntimeError("No desktop")
        self.deny("delete_checklist", GROUP)
        self.deny("delete_checklist", dict(GROUP, checklist_id="other"))
        self.deny("delete_checklist_item", dict(ITEM, item_id="other"))
        for changes in ({"parent": "j"}, {"parent": "i"}, {"parent": "other"}, {"resolved": 1},
                        {"name": " "}, {"assignee": "-1"}, {}, {"url": "x"}):
            self.deny("edit_checklist_item", dict(ITEM, **changes))
        self.deny("edit_checklist", dict(GROUP, position=True))
        self.deny("list_checklists", {"task_id": "../user"})
        self.request.return_value = dict(RECORD, team_id="other")
        self.deny("create_checklist", dict(TASK, name="name"))
        self.deny("list_checklists", TASK)

    def test_identity(self):
        self.request.side_effect = [{"user": {"id": 1}}, {"teams": [{"id": c.WORKSPACE}]},
                                    {"user": {"id": 2}}, {"user": {"id": 1}}, {"teams": []}]
        c.verify("1", "dummy")
        for _ in range(2):
            with self.assertRaises(c.Failure):
                c.verify("1", "dummy")

    def test_mcp(self):
        msgs = [{"id": 1, "method": "initialize"}, {"method": "notifications/initialized"},
                {"id": 2, "method": "tools/list"}, {"method": "tools/call", "params": {
                    "name": "delete_checklist", "arguments": GROUP}},
                {"id": 3, "method": "tools/call", "params": {"name": "edit_checklist_item",
                    "arguments": dict(ITEM, resolved=1)}}]
        lines = "".join(json.dumps(dict(m, jsonrpc="2.0")) + "\n" for m in msgs)
        proc = subprocess.run([sys.executable, "-I", str(ROOT / "checklists.py"), "serve",
                               "--workspace", c.WORKSPACE, "--account", c.ACCOUNT],
                              input=lines, capture_output=True, text=True, check=True, timeout=8)
        self.assertFalse(proc.stderr)
        init, listing, denied = [json.loads(line)["result"] for line in proc.stdout.splitlines()]
        self.assertIn("tools", init["capabilities"])
        self.assertEqual(len(listing["tools"]), 7)
        self.assertTrue(denied["isError"])


class Installation(unittest.TestCase):
    def test_staging(self):
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "install path"
            script = install.stage(ROOT, dest)
            self.assertEqual(script, install.stage(ROOT, dest))
            self.assertEqual({p.name for p in script.parent.iterdir()}, {"checklists.py", "tools.json"})
            script.write_text("local changes", encoding="utf-8")
            with self.assertRaises(SystemExit):
                install.stage(ROOT, dest)
            self.assertEqual(script.read_text(encoding="utf-8"), "local changes")

    def test_config(self):
        import io
        import tomllib
        args = ["install.py", "--workspace", "1234", "--account", "1"]
        for mode in ("toml", "json"):
            stdout = io.StringIO()
            calls = [Mock(returncode=0), Mock(stdout='{"result":{}}\n' + json.dumps({"result": {"tools": c.TOOLS}}))]
            with patch.object(sys, "argv", args + ["--format", mode]), patch.object(sys, "stdout", stdout), \
                    patch.object(sys, "stderr", io.StringIO()), patch.object(install, "stage", return_value=ROOT / "checklists.py"), \
                    patch.object(subprocess, "run", side_effect=calls) as run:
                install.main()
            cfg = (tomllib.loads(stdout.getvalue())["mcp_servers"] if mode == "toml"
                   else json.loads(stdout.getvalue())["mcpServers"])
            entry = cfg["clickup_checklists"]
            self.assertEqual(entry["args"][-5:], ["serve", "--workspace", "1234", "--account", "1"])
            self.assertEqual([entry["command"], *entry["args"]], run.call_args.args[0])
            self.assertIn("verify", run.call_args_list[0].args[0])
            self.assertNotIn("setup", run.call_args_list[0].args[0])


class Security(unittest.TestCase):
    def test_http(self):
        with patch.object(c.http.client, "HTTPSConnection") as conn:
            conn.return_value.getresponse.return_value.status = 302
            with self.assertRaises(c.Failure):
                c.request("dummy", "GET", "user")
            conn.assert_called_once_with("api.clickup.com", timeout=18)
            self.assertEqual(conn.return_value.request.call_count, 1)

    def test_hidden_input(self):
        with patch.object(c, "private_prompt", return_value=None), patch.object(c, "store") as vault:
            with self.assertRaises(c.Failure):
                c.setup()
            vault.assert_not_called()

    def test_setup(self):
        dummy = "pk_" + "x"*20
        for platform in ("darwin", "win32", "linux"):
            with patch.object(c.sys, "platform", platform), patch.object(c, "private_prompt", return_value=dummy), \
                    patch.object(c, "verify") as verify, patch.object(c, "store") as vault:
                vault.side_effect = lambda action, *args: (vault.call_args_list[0].args[1] if action == "get" else None)
                with patch("builtins.print"):
                    c.setup()
                verify.assert_called_once_with("1", dummy)
                self.assertEqual(vault.call_args_list[0].args[0], "set")
                vault.reset_mock()
                verify.side_effect = c.Failure("different user")
                with self.assertRaises(c.Failure):
                    c.setup()
                vault.assert_not_called()

    def test_vault_selection(self):
        with patch.object(c.sys, "platform", "win32"), patch.object(c, "windows_store") as win:
            c.store("set", b"test")
            win.assert_called_once_with("set", b"test")
        with patch.object(c.sys, "platform", "linux"), patch.object(c.subprocess, "run", return_value=Mock(returncode=0, stdout=b"")) as proc:
            c.store("set", b"dummy")
            self.assertNotIn("dummy", str(proc.call_args.args))
            self.assertEqual(proc.call_args.kwargs["input"], b"dummy")

    @unittest.skipUnless(desktop, "Run with --desktop to check the vault and dialog")
    def test_desktop(self):
        import tkinter as tk
        with patch.object(c, "SERVICE", c.SERVICE + ".test." + uuid.uuid4().hex):
            c.store("set", b"test-value")
            try:
                self.assertEqual(c.store("get"), b"test-value")
                c.store("set", b"updated")
                self.assertEqual(c.store("get"), b"updated")
            finally:
                c.store("remove")
            with self.assertRaises(c.Failure):
                c.store("get")
        root = tk.Tk()
        root.after(350, root.destroy)
        with patch.object(tk, "Tk", return_value=root):
            self.assertFalse(c.confirm("Test only. Closing automatically."))


if __name__ == "__main__":
    unittest.main(verbosity=2)
