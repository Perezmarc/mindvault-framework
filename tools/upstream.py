#!/usr/bin/env python3
"""Keep a vault in sync with the mindvault framework repository (`upstream`).

Model: the framework repo (public) holds only the framework files listed in
`.mindvault/framework.txt`. Each vault is a separate private repo whose
`upstream` remote points at the framework. Upstream is authoritative for the
framework paths; the vault owns everything else (its notes and VAULT.md).
Sync copies the framework paths from upstream instead of `git merge`, so it
never touches notes, never conflicts, and keeps working if upstream history is
squashed or rewritten.

Usage (from the vault root):
  python3 tools/upstream.py sync          fetch upstream, copy framework, commit
  python3 tools/upstream.py check         exit 1 if the vault is behind upstream
  python3 tools/upstream.py pre-push      run by .githooks/pre-push
  python3 tools/upstream.py init --origin <url> [--owner NAME] [--timezone TZ] [--language LANG]
                                          turn a clone of the framework into a new vault
  python3 tools/upstream.py framework-check
                                          in the framework repo: fail if notes are tracked

Options: --remote NAME (default upstream), --ref BRANCH (default main).
In the framework repo itself (no `upstream` remote) sync and check do nothing.
"""
import argparse
import fnmatch
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MANIFEST = ".mindvault/framework.txt"
LOCK = ".mindvault/upstream.lock"
DEFAULT_UPSTREAM = "https://github.com/Perezmarc/mindvault-framework.git"
CONTENT_DIRS = ["inbox", "journal", "areas", "projects", "people", "ideas",
                "resources", "archive", "views"]


def git(*args, check=True, capture=True):
    r = subprocess.run(["git", *args], cwd=ROOT, text=True,
                       capture_output=capture)
    if check and r.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{r.stderr.strip()}")
    return r.stdout.strip() if capture else ""


def has_remote(name):
    return name in git("remote").split()


def parse_manifest(text):
    """Return (include, exclude) path patterns. `!pattern` excludes."""
    inc, exc = [], []
    for line in text.splitlines():
        line = line.split("#", 1)[0].strip()
        if not line:
            continue
        (exc if line.startswith("!") else inc).append(line.lstrip("!").rstrip("/"))
    return inc, exc


def covered(path, inc, exc):
    def match(p, pat):
        return p == pat or p.startswith(pat + "/") or fnmatch.fnmatch(p, pat)
    return any(match(path, p) for p in inc) and not any(match(path, p) for p in exc)


def tree_files(rev, inc, exc):
    out = git("ls-tree", "-r", "--name-only", rev)
    return {f for f in out.splitlines() if covered(f, inc, exc)}


def read_lock():
    p = ROOT / LOCK
    if not p.exists():
        return {}
    return dict(line.split("=", 1) for line in p.read_text().split()
                if "=" in line)


def fetch(remote, ref):
    r = subprocess.run(["git", "fetch", "--quiet", remote, ref], cwd=ROOT,
                       text=True, capture_output=True)
    if r.returncode != 0:
        return None, r.stderr.strip()
    return git("rev-parse", "FETCH_HEAD"), ""


def dirty():
    return bool(git("status", "--porcelain"))


def sync(remote, ref, commit=True, quiet=False):
    """Copy framework paths from upstream. Return True if something changed."""
    if not has_remote(remote):
        if not quiet:
            print(f"No '{remote}' remote: this is the framework repo, nothing to sync.")
        return False
    sha, err = fetch(remote, ref)
    if not sha:
        raise SystemExit(f"Could not fetch {remote}/{ref}: {err}")
    lock = read_lock()
    if lock.get("commit") == sha and not quiet:
        print(f"Framework already at {remote}/{ref} {sha[:8]}.")
    inc, exc = parse_manifest(git("show", f"{sha}:{MANIFEST}"))
    new_files = tree_files(sha, inc, exc)
    here = {f for f in git("ls-files").splitlines() if covered(f, inc, exc)}

    # Framework paths mirror upstream: copy what upstream has, remove what it
    # no longer has. Excluded patterns (for example .claude/skills/my-*) and
    # every content path are never touched.
    git("checkout", sha, "--", *sorted(new_files))
    gone = sorted(here - new_files)
    if gone:
        git("rm", "--quiet", "-r", "--", *gone)
    (ROOT / LOCK).parent.mkdir(exist_ok=True)
    (ROOT / LOCK).write_text(f"remote={remote}\nref={ref}\ncommit={sha}\n"
                             f"synced={date.today().isoformat()}\n")
    git("add", "--", LOCK, *sorted(new_files))
    changed = bool(git("diff", "--cached", "--name-only"))
    if changed and commit:
        git("commit", "--quiet", "-m",
            f"structure: sync framework from {remote}/{ref} {sha[:8]}")
        print(f"Framework updated to {remote}/{ref} {sha[:8]} and committed.")
    return changed


def check(remote, ref):
    if not has_remote(remote):
        return 0
    sha, err = fetch(remote, ref)
    if not sha:
        print(f"warning: could not fetch {remote}/{ref} ({err}).")
        return 2
    if read_lock().get("commit") != sha:
        print(f"Vault is behind {remote}/{ref} ({sha[:8]}). "
              "Run: python3 tools/upstream.py sync")
        return 1
    print(f"Framework up to date ({sha[:8]}).")
    return 0


def pre_push(remote, ref):
    if not has_remote(remote):
        return framework_check()
    status = check(remote, ref)
    if status == 2:
        # Never block saving notes because upstream is unreachable.
        print("warning: pushing without checking the framework; "
              "sync it on the next push.", file=sys.stderr)
        return 0
    if status == 0:
        return 0
    if dirty():
        print("Commit or stash your changes, then run "
              "`python3 tools/upstream.py sync` and push again.", file=sys.stderr)
        return 1
    sync(remote, ref, quiet=True)
    print("The framework was updated from upstream and committed. "
          "Run `git push` again.", file=sys.stderr)
    return 1


def framework_check():
    """The framework repo must never carry notes or derived files."""
    tracked = git("ls-files").splitlines()
    bad = [f for f in tracked
           if (f.split("/")[0] in CONTENT_DIRS and not f.endswith(".gitkeep"))
           or f in ("INDEX.md", "VAULT.md", LOCK)]
    if bad:
        print("Framework repo must not contain vault content:", file=sys.stderr)
        for f in bad[:20]:
            print(f"  {f}", file=sys.stderr)
        return 1
    return 0


VAULT_TEMPLATE = """# Vault

Settings for this vault. The framework (`CLAUDE.md`, skills, templates, tools)
comes from the `upstream` repository and is never edited here; this file and the
notes belong to this vault.

- Owner: {owner}
- Owner's language: {language}
- Time zone: {timezone}
- Vault repository: {origin}
- Framework (upstream): {upstream}

## Vault rules

Rules for this vault only. They add to `CLAUDE.md` and win where they differ.
"""

LIFE_ROADMAP = """---
type: area
title: Life roadmap
summary: Overall vision, values and long-term direction.
status: active
priority: medium
next_action:
created: {d}
updated: {d}
---

## Context
**Direction:** Not stated yet.

## Log
- {d}: Created.
"""


def init(args):
    upstream_url = args.upstream_url
    if has_remote("upstream"):
        upstream_url = git("remote", "get-url", "upstream")
    elif has_remote("origin") and not args.origin:
        raise SystemExit("Pass --origin <url of the new, empty, private vault repo>.")
    elif has_remote("origin") and git("remote", "get-url", "origin").rstrip("/").removesuffix(".git") \
            == upstream_url.rstrip("/").removesuffix(".git"):
        git("remote", "rename", "origin", "upstream")
    else:
        git("remote", "add", "upstream", upstream_url)
    if args.origin:
        if has_remote("origin"):
            git("remote", "set-url", "origin", args.origin)
        else:
            git("remote", "add", "origin", args.origin)
    git("config", "core.hooksPath", ".githooks")
    sync("upstream", args.ref, commit=False, quiet=True)

    d = date.today().isoformat()
    vault_md = ROOT / "VAULT.md"
    if not vault_md.exists():
        vault_md.write_text(VAULT_TEMPLATE.format(
            owner=args.owner or "(name)", language=args.language,
            timezone=args.timezone, origin=args.origin or git("remote", "get-url", "origin"),
            upstream=upstream_url))
    roadmap = ROOT / "areas" / "life-roadmap.md"
    if not roadmap.exists():
        roadmap.parent.mkdir(exist_ok=True)
        roadmap.write_text(LIFE_ROADMAP.format(d=d))
    for d_ in CONTENT_DIRS:
        (ROOT / d_).mkdir(exist_ok=True)
        if not any((ROOT / d_).iterdir()):
            (ROOT / d_ / ".gitkeep").touch()
    subprocess.run([sys.executable, "tools/build.py"], cwd=ROOT, check=True)
    git("add", "-A")
    if git("diff", "--cached", "--name-only"):
        git("commit", "--quiet", "-m", "structure: initialise vault from upstream framework")
    print("Vault ready. Push it with: git push -u origin main")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("command", choices=["sync", "check", "pre-push", "init",
                                        "framework-check"])
    ap.add_argument("--remote", default="upstream")
    ap.add_argument("--ref", default="main")
    ap.add_argument("--origin", help="init: URL of the new private vault repo")
    ap.add_argument("--upstream-url", default=DEFAULT_UPSTREAM)
    ap.add_argument("--owner", default="")
    ap.add_argument("--language", default="English")
    ap.add_argument("--timezone", default="Europe/Rome")
    a = ap.parse_args()
    if a.command == "sync":
        sync(a.remote, a.ref)
        return 0
    if a.command == "check":
        return min(check(a.remote, a.ref), 1)
    if a.command == "pre-push":
        return pre_push(a.remote, a.ref)
    if a.command == "framework-check":
        return framework_check()
    return init(a)


if __name__ == "__main__":
    sys.exit(main())
