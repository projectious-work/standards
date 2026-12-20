# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The only place that starts a process: git."""
import os, subprocess

from .console import fail

GIT_TIMEOUT = 300


def git(repo, *args, stdin=None, strip=True):
    """Run git with an argument list; return stdout, or None on failure.
    Output is decoded as UTF-8 whatever the locale; undecodable bytes are
    kept as surrogate escapes so paths still round-trip."""
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0"}
    for var in ("GIT_DIR", "GIT_WORK_TREE", "GIT_OBJECT_DIRECTORY",
                "GIT_COMMON_DIR"):
        # git -C <repo> would resolve a relative path against <repo>.
        if env.get(var) and not os.path.isabs(env[var]):
            env[var] = os.path.abspath(env[var])
    try:
        r = subprocess.run(["git", "-C", str(repo), "-c", "core.quotepath=off",
                            *args], input=stdin, capture_output=True,
                           encoding="utf-8", errors="surrogateescape",
                           timeout=GIT_TIMEOUT, stdin=None if stdin is not None
                           else subprocess.DEVNULL,
                           env=env)
    except FileNotFoundError:
        fail("git is required but was not found; install git and rerun")
    except subprocess.TimeoutExpired:
        fail(f"git {args[0]} in {repo} timed out after {GIT_TIMEOUT} s; fix: "
             "check the repository (for example a lock or a slow filesystem) "
             "and rerun")
    if r.returncode != 0:
        return None
    return r.stdout.strip() if strip else r.stdout
