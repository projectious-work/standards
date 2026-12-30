# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The command check-plan."""
import datetime, json, sys

from ..formats import load_toml, validate
from ..foundation import (
    NOT_UTF8, OUTSIDE, SETTINGS, SETTINGS_SCHEMA, commit_message, finding_exit, git_exact,
    inside, parse_options, read, read_bytes, shown, usage_error,
)
from .matrix import (
    CHECK_DATA, compared_plan, plan_of, preset_name, read_check_data, target_settings,
)
from .proof import PROOF_BYTES, judge_proof, no_matrix, parse_entry

USAGE = "check-plan: expected [<occasion> [--base <ref>] [--proof <file> | --commit <ref>]]"
CELL = 8   # the longest value with its star


def stop(findings):
    finding_exit([f"check-plan: {f}" for f in findings])


def parse_check_plan(rest):
    """(occasion or None, options)."""
    opts, operands = parse_options("check-plan", rest, ("--base", "--proof", "--commit"))
    if len(operands) > 1 or {"--proof", "--commit"} <= set(opts) or (opts and not operands):
        usage_error(USAGE)
    return operands[0] if operands else None, opts


def commit_and_tree(repo, ref):
    """(commit, tree) that a name means; exit 1 when it means none."""
    out, err = git_exact(repo, "-c", "core.warnAmbiguousRefs=true", "rev-parse", "--verify",
                         "--end-of-options", f"{ref}^{{commit}}")
    if ref != "HEAD" and "is ambiguous" in err:
        stop([f"{shown(ref)} has more than one meaning in this clone; fix: give the full name, "
              "for example refs/heads/main"])
    tree = git_exact(repo, "rev-parse", "--verify", f"{out.strip()}^{{tree}}")[0] if out else None
    if not tree:
        stop([f"{shown(ref)} names no commit here; fix: fetch it or correct the name"])
    return out.strip(), tree.strip()


def valid_settings(text, bundle):
    """standards.toml as data; exit 1 with its errors when it breaks its form."""
    try:
        text.encode("utf-8")   # bytes of a commit that are no UTF-8 fail here
        data = load_toml(text)
    except ValueError as e:
        finding_exit([f"{SETTINGS}: not valid TOML ({e}); fix: correct the syntax"])
    errors, schema = [], json.loads(read(bundle / SETTINGS_SCHEMA))
    validate(data, schema, schema, [], errors)
    if errors:
        finding_exit([f"{SETTINGS}: {a}: {c}; fix: {f}" for a, c, f in errors])
    return data


def settings_here(repo, bundle):
    """The settings of the work tree."""
    path = repo / SETTINGS
    if not path.is_file():
        return {}
    if not inside(repo, path):
        finding_exit([f"{SETTINGS}: {OUTSIDE}"])
    try:
        text = read(path)
    except UnicodeDecodeError:
        finding_exit([f"{SETTINGS}: {NOT_UTF8}"])
    return valid_settings(text, bundle)


def settings_at(repo, bundle, commit):
    """The settings of a commit."""
    if not git_exact(repo, "ls-tree", "--full-tree", commit, "--", SETTINGS)[0]:
        return {}
    text = git_exact(repo, "cat-file", "blob", f"{commit}:{SETTINGS}")[0]
    if text is None:
        finding_exit([f"{SETTINGS}: cannot be read in {commit[:12]}; fix: make it a regular "
                      "file, and fetch what this clone lacks"])
    return valid_settings(text, bundle)


def settings_of_target(repo, data, ref):
    """(commit, what counts of its settings, or None if they cannot be read)."""
    commit = commit_and_tree(repo, ref)[0]
    listed = git_exact(repo, "ls-tree", "--full-tree", commit, "--", SETTINGS)[0]
    if listed == "":
        return commit, {}
    text = git_exact(repo, "cat-file", "blob", f"{commit}:{SETTINGS}")[0]
    if text is None and listed and " blob " not in listed:
        text = "="   # a directory: no more to read than in a broken file
    if text is None:
        stop([f"this clone does not hold {SETTINGS} of {shown(ref)}; fix: use a full clone, or "
              "fetch what is missing"])
    try:
        text.encode("utf-8")
        target = target_settings(data, load_toml(text))
    except (ValueError, RecursionError):
        target = None
    if target is None:
        note(f"{SETTINGS} of {shown(ref)} cannot be read, so only the values here count; fix: "
             "repair it there")
    return commit, target


def note(text):
    print(f"note: check-plan: {text}", file=sys.stderr)


def note_weaker(weaker, occasion, ref):
    for check, cells in weaker.items():
        if occasion in cells:
            here, there = cells[occasion]
            note(f"{check}: {here} here, but {there} in {shown(ref)}; the stronger value applies")


def print_matrix(data, plan, preset, changed):
    note = f", {changed} values changed in {SETTINGS}" if changed else ""
    print(f"preset: {preset}{note}")
    names = ["check", *plan]
    rows = [["check", *data["occasions"]]]
    for row in data["check"]:
        core = row.get("core", [])
        rows.append([row["id"], *(value + ("*" if o in core else "")
                                  for o, value in plan[row["id"]].items())])
    widths = [max(map(len, names))] + [max(len(o), CELL) for o in data["occasions"]]
    for row in rows:
        print("  ".join(text.ljust(w) for text, w in zip(row, widths)).rstrip())
    print(f"* core: another value needs an exception to {data['core_rule']}")


def print_accepted(data, occasion, tree, lines, weaker, compared):
    checks = {row["id"] for row in data["check"]}
    entries = [parse_entry(line, checks)[0] for line in lines[1:]]
    counts = {what: sum(e["result"] in results for e in entries) for what, results in (
        ("passed", ("passed", "empty")), ("not applicable", ("not applicable",)),
        ("skipped", ("skipped",)))}
    print(f"checks: {occasion}, tree {tree[:12]}: accepted "
          f"({', '.join(f'{n} {what}' for what, n in counts.items())})")
    by_check = {e["check"]: e for e in entries}
    for row in data["check"]:
        entry = by_check.get(row["id"], {})
        if entry.get("result") == "skipped":
            print(f"  skipped: {row['id']} by {entry['name']}: {entry['reason']}")
        elif entry.get("result") == "empty":
            print(f"  empty: {row['id']}: {entry['reason']}")
        if occasion in weaker.get(row["id"], {}):
            here, there = weaker[row["id"]][occasion]
            print(f"  weaker here: {row['id']}: {here}, but {there} in {compared[0]}")
    print(f"compared with: {' '.join(compared)}")


def cmd_check_plan(repo, bundle, rest):
    """Print the checks that are due, or compare a proof with them."""
    occasion, opts = parse_check_plan(rest)
    data, broken = read_check_data(bundle)
    if broken:
        stop([f"{CHECK_DATA}: {a}: {c}; fix: {f}" for a, c, f in broken])
    if data is None:
        stop([no_matrix()])
    if occasion is not None and occasion not in data["occasions"]:
        usage_error(f"check-plan: {shown(occasion)} is none of {', '.join(data['occasions'])}")
    today = datetime.date.today()
    ref, target, compared = opts.pop("--base", None), None, ["nothing"]
    if ref is not None:
        base, target = settings_of_target(repo, data, ref)
        unread = f", whose {SETTINGS} cannot be read" if target is None else ""
        compared = [shown(ref), f"({base[:12]}){unread}"]
    if opts:
        (option, name), = opts.items()
        commit, tree = commit_and_tree(repo, name if option == "--commit" else "HEAD")
        settings = settings_at(repo, bundle, commit)
        text = (commit_message(repo, commit) if option == "--commit"
                else read_bytes(name, PROOF_BYTES))
        findings, lines = judge_proof(text, name, occasion, tree, settings, bundle, today,
                                      target, ref)
        weaker = compared_plan(data, settings, target, bundle, today)[1]
        if findings:
            note_weaker(weaker, occasion, ref)
            stop(findings)
        return print_accepted(data, occasion, tree, lines, weaker, compared)
    settings = settings_here(repo, bundle)
    if occasion is None:
        preset = preset_name(settings, bundle)
        plan = plan_of(data, settings, preset, today)
        changed = sum(value != row[preset][o] for row in data["check"]
                      for o, value in plan[row["id"]].items())
        return print_matrix(data, plan, preset, changed)
    plan, weaker = compared_plan(data, settings, target, bundle, today)
    note_weaker(weaker, occasion, ref)
    for check, cells in plan.items():
        if cells[occasion] != "never":
            print(f"{check} {cells[occasion]}")
