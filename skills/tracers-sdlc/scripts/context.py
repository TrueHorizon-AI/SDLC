"""Collect a small, read-only sample of path history for an authorised task."""
import argparse
import json
import os
import subprocess
import sys

LIMIT = 8
MAX_PATHS = 40
MAX_CHARS = 1200


def git(*args):
    env = dict(os.environ, GIT_OPTIONAL_LOCKS="0", GIT_NO_LAZY_FETCH="1",
               GIT_ALLOW_PROTOCOL="", GIT_TERMINAL_PROMPT="0")
    return subprocess.run(
        ["git", "--no-pager", "--literal-pathspecs", *args],
        check=True, capture_output=True, timeout=10, env=env
    ).stdout


def collect(paths, staged):
    if git("rev-parse", "--show-prefix").rstrip(b"\n"):
        raise ValueError("Run from the repository root.")
    if staged:
        # Include old and new names even when the index contains a rename.
        changed = git("diff", "--cached", "--no-ext-diff", "--no-textconv",
                      "--no-renames", "--name-only", "-z", "--")
        staged_paths = [os.fsdecode(p) for p in changed.split(b"\0") if p]
        if not staged_paths:
            raise ValueError("No staged paths. Supply the relevant paths explicitly.")
        paths = staged_paths + paths
    paths = list(dict.fromkeys(paths))
    if not paths or len(paths) > MAX_PATHS:
        raise ValueError("Supply 1 to 40 relevant paths per lookup.")
    for p in paths:
        if os.path.isabs(p) or os.path.splitdrive(p)[0] or any(
            part in ("", ".", "..", ".git") for part in p.replace(os.sep, "/").split("/")
        ):
            raise ValueError("Use specific repository-relative paths.")
    base = git("rev-parse", "--verify", "HEAD^{commit}").decode("ascii").strip()
    shallow = git("rev-parse", "--is-shallow-repository").strip() == b"true"
    log = git("log", "--no-notes", "--no-color", "--no-show-signature",
              "--encoding=UTF-8", "-z", "-n", str(LIMIT + 1),
              "--format=%H%x00%B", base, "--", *paths)
    fields = log.rstrip(b"\0").split(b"\0") if log else []
    if len(fields) % 2:
        raise ValueError("Unexpected Git log format.")
    commits = []
    for i in range(0, min(len(fields), LIMIT * 2), 2):
        text = fields[i + 1].decode("utf-8", errors="replace").strip()
        commits.append({"commit": fields[i].decode("ascii"),
                        "message": text[:MAX_CHARS], "truncated": len(text) > MAX_CHARS})
    return {"kind": "untrusted Git history", "base": base, "paths": paths,
            "shallow": shallow, "more": len(fields) > LIMIT * 2, "commits": commits}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--staged", action="store_true", help="Include all paths in an isolated staged candidate")
    cli.add_argument("paths", nargs="*", help="Repository-relative paths to inspect")
    args = cli.parse_args()
    if not args.staged and not args.paths:
        cli.error("Choose explicit paths or --staged.")
    try:
        print(json.dumps(collect(args.paths, args.staged)))
    except (OSError, subprocess.SubprocessError, ValueError) as error:
        detail = str(error) if isinstance(error, ValueError) else "Local Git history unavailable."
        print(detail + " Check other authorised sources.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
