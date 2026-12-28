# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The only place that starts a process: git."""
import os, subprocess

from .console import fail

GIT_TIMEOUT = 300


def git(repo, *args, stdin=None, strip=True, exact=None):
    """Run git with an argument list; return stdout, or None on failure.
    Output is decoded as UTF-8 whatever the locale; undecodable bytes are
    kept as surrogate escapes so paths still round-trip. `exact` is for
    git_exact: a further environment; the finished process is returned, in bytes."""
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0",
           **(exact or {})}
    for var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_OBJECT_DIRECTORY",
                "GIT_COMMON_DIR"):
        # git -C <repo> would resolve a relative path against <repo>.
        if env.get(var) and not os.path.isabs(env[var]):
            env[var] = os.path.abspath(env[var])
    text = {} if exact else {"encoding": "utf-8", "errors": "surrogateescape"}
    try:
        r = subprocess.run(["git", "-C", str(repo), "-c", "core.quotepath=off",
                            *args], input=stdin, capture_output=True,
                           timeout=GIT_TIMEOUT, stdin=None if stdin is not None
                           else subprocess.DEVNULL,
                           env=env, **text)
    except FileNotFoundError:
        fail("git is required but was not found; install git and rerun")
    except subprocess.TimeoutExpired:
        fail(f"git {args[0]} in {repo} timed out after {GIT_TIMEOUT} s; fix: "
             "check the repository (for example a lock or a slow filesystem) "
             "and rerun")
    if exact:
        return r
    if r.returncode != 0:
        return None
    return r.stdout.strip() if strip else r.stdout


def git_exact(repo, *args):
    """(stdout or None, stderr) of git on exactly what the commits hold: every byte
    of a path, a carriage return included, without local replacements and grafts, and
    without fetching what a partial clone lacks."""
    r = git(repo, *args, exact={
        "GIT_NO_REPLACE_OBJECTS": "1", "GIT_GRAFT_FILE": os.devnull,
        "GIT_ALLOW_PROTOCOL": "", "GIT_NO_LAZY_FETCH": "1", "LC_ALL": "C"})
    out, err = (raw.decode("utf-8", "surrogateescape") for raw in (r.stdout, r.stderr))
    return out if r.returncode == 0 else None, err


def commit_message(repo, commit):
    """The message of a commit as the bytes that git holds, or None."""
    raw = git_exact(repo, "cat-file", "commit", commit)[0]
    if raw is None:
        return None
    return raw.partition("\n\n")[2].encode("utf-8", "surrogateescape")
