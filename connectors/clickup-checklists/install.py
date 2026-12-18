"""Stage a private, versioned copy and print the local MCP settings."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile


def stage(source, dest):
    files = {name: (source / name).read_bytes() for name in ("checklists.py", "tools.json")}
    digest = sha256()
    for name, data in files.items():
        digest.update(name.encode() + b"\0" + sha256(data).digest())
    target = dest / digest.hexdigest()[:20]
    dest.mkdir(parents=True, exist_ok=True, mode=0o700)
    if not target.exists():
        with tempfile.TemporaryDirectory(dir=dest) as temp:
            folder = Path(temp) / "server"
            folder.mkdir(mode=0o700)
            for name, data in files.items():
                (folder / name).write_bytes(data)
            folder.rename(target)
    for name, data in files.items():
        path = target / name
        if target.is_symlink() or path.is_symlink() or path.read_bytes() != data:
            raise SystemExit("Installed files differ. Inspect local changes before continuing.")
    return target / "checklists.py"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--account", required=True)
    parser.add_argument("--setup", action="store_true", help="Open local password dialog to create or replace the credential")
    parser.add_argument("--format", choices=("toml", "json"), default="toml")
    args = parser.parse_args()
    if sys.version_info < (3, 11):
        parser.error("Use Python 3.11+ with Tk.")
    if not all(re.fullmatch(r"[1-9][0-9]{0,18}", s) for s in (args.workspace, args.account)):
        parser.error("Supply numeric ClickUp workspace and user IDs.")
    base = Path(os.environ["LOCALAPPDATA"]) if sys.platform == "win32" else Path.home() / ".local" / "share"
    server = stage(Path(__file__).resolve().parent, base / "truehorizon" / "clickup-checklists")
    opts = ["--workspace", args.workspace, "--account", args.account]
    python = sys.executable
    prefix = ["-I", "-B", str(server)]
    for action in (["setup", "verify"] if args.setup else ["verify"]):
        result = subprocess.run([python, *prefix, action, *opts], stdout=sys.stderr)
        if result.returncode:
            raise SystemExit("Verification failed. Check IDs and vault access. Use --setup only for a new or replacement token.")
    cmd = [*prefix, "serve", *opts]
    messages = [{"id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18",
                 "capabilities": {}, "clientInfo": {"name": "setup", "version": "1"}}},
                {"method": "notifications/initialized"}, {"id": 2, "method": "tools/list"}]
    wire = "".join(json.dumps(dict(m, jsonrpc="2.0")) + "\n" for m in messages)
    out = subprocess.run([python, *cmd], input=wire, text=True, capture_output=True, timeout=15, check=True)
    init, tools = map(json.loads, out.stdout.splitlines())
    expected = json.loads(server.with_name("tools.json").read_text(encoding="utf-8"))
    if "result" not in init or tools["result"]["tools"] != expected or len(expected) != 7:
        raise SystemExit("Unexpected MCP discovery response.")
    print("Verified all seven checklist tools.", file=sys.stderr)
    if args.format == "json":
        print(json.dumps({"mcpServers": {"clickup_checklists": {"command": python, "args": cmd}}}, indent=2))
    else:
        print("[mcp_servers.clickup_checklists]")
        print("command =", json.dumps(python, ensure_ascii=False))
        print("args =", json.dumps(cmd, ensure_ascii=False))
        print("tool_timeout_sec = 120")


if __name__ == "__main__":
    main()
