# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The new-standard command."""
import contextlib, io, os, sys

from ..bundle import (
    DiskSrc, MemSrc, lint_manifest, parse_manifest, require_inside, require_manifest,
)
from ..foundation import (
    MANIFEST, MANIFEST_SCHEMA, SKILL_PREFIX, SOURCE_PREFIX, TEMPLATES, finding_exit,
    parse_options, qualify, read, shown, symlink_finding, unsafe_target, usage_error,
)
from ..views import plan_views, run_actions
from .edits import edit_manifest, insert_readme_row, prefix_owner
from .journal import Journal, read_template
from .texts import (
    FILE_RE, KINDS_WITH_PLACEMENT, KIND_NAMES, LANG_FILE_RE, LANG_PREFIX_RE, PREFIX_RE,
    TEXT_MAX, md_escape, one_line, render,
)

NEXT_STEPS_STANDARD = """\
next steps:
  1. resolve each {{decide: ...}} placeholder in standards/%s
  2. write the rules and the agent briefing
  3. run: python3 scripts/standards.py sync
  4. run: python3 scripts/standards.py sync --check
  5. add an entry under [Unreleased] in CHANGELOG.md"""


def cmd_new_standard(root, rest):
    opts, operands = parse_options(
        "new-standard", rest,
        {"--file", "--prefix", "--kind", "--title", "--skill", "--on-demand"})
    if operands:
        usage_error(f"new-standard: unexpected operand {shown(operands[0])}")
    for o in ("--file", "--prefix", "--kind", "--title"):
        if o not in opts:
            usage_error(f"new-standard: {o} is required")
    kind, skill, on_demand = (opts["--kind"], opts.get("--skill"),
                              opts.get("--on-demand"))
    if skill is not None and on_demand is not None:
        usage_error("new-standard: --skill and --on-demand exclude each other")
    if kind in ("always-on", "language") and (skill is not None
                                             or on_demand is not None):
        usage_error(f"new-standard: --{'skill' if skill is not None else 'on-demand'}"
                    f" is not allowed for kind {kind}")
    if kind in KINDS_WITH_PLACEMENT and skill is None and on_demand is None:
        usage_error(f"new-standard: --skill or --on-demand is required for kind {kind}")
    file_, prefix, title_ = opts["--file"], opts["--prefix"], opts["--title"]
    bundle = root / "standards"
    linked = [symlink_finding(p.relative_to(root).as_posix())
              for p in (bundle / "README.md", bundle / MANIFEST,
                        *([bundle / "languages"] if kind == "language" else []))
              if unsafe_target(root, p)]
    if linked:
        finding_exit(linked)
    require_inside(root, "standards", TEMPLATES)
    m = require_manifest(bundle, SOURCE_PREFIX)
    lang = kind == "language"
    file_rx, prefix_rx = ((LANG_FILE_RE, LANG_PREFIX_RE) if lang
                          else (FILE_RE, PREFIX_RE))
    findings = []
    if not file_rx.fullmatch(file_):
        findings.append(f"--file {shown(file_)}: not a plain file name matching "
                        f"{file_rx.pattern}; fix: use lower-case letters, "
                        "digits, and hyphens")
    elif (bundle / file_).exists() or (bundle / file_).is_symlink():
        findings.append(f"standards/{file_}: file exists; fix: choose another "
                        "--file or edit the existing standard")
    if not prefix_rx.fullmatch(prefix):
        findings.append(f"--prefix {shown(prefix)}: does not match "
                        f"{prefix_rx.pattern}; fix: use letters like SEC "
                        "(language: LNG-PY)")
    else:
        where = prefix_owner(bundle, prefix)
        if where:
            findings.append(f"--prefix {prefix}: prefix already defined in "
                            f"standards/{where}; fix: choose an unused prefix")
    if kind not in KIND_NAMES:
        findings.append(f"--kind {shown(kind)}: unknown kind; fix: use one of "
                        + ", ".join(KIND_NAMES))
    if not one_line(title_):
        findings.append("--title: title must be one non-empty line of at most "
                        f"{TEXT_MAX} characters; fix: shorten or correct it")
    if skill is not None and not skill.startswith(SKILL_PREFIX):
        findings.append(f"--skill {shown(skill)}: skill name must start with "
                        f"{SKILL_PREFIX}; fix: use a name like s-example")
    if on_demand is not None and on_demand not in {s for s, _, _ in m.skills}:
        findings.append(f"--on-demand {shown(on_demand)}: no such skill in "
                        "standards/bundle.toml; fix: use an existing skill name")
    if findings:
        finding_exit(findings)

    template = read_template(root, "standards", f"{kind}.md")
    std_text = render(template, {"title": md_escape(title_), "prefix": prefix,
                                 "file": file_})
    readme_path, manifest_path = bundle / "README.md", bundle / MANIFEST
    readme_new = insert_readme_row(read(readme_path), file_, prefix) \
        if readme_path.is_file() else None
    if readme_new is None:
        finding_exit(["standards/README.md: no prefix table with the header "
                      "'| File | Prefix |'; fix: add the table"])
    manifest_new, placement = edit_manifest(read(manifest_path), kind, file_,
                                            title_, skill, on_demand)
    m2, findings = parse_manifest(manifest_new, read(bundle / MANIFEST_SCHEMA))
    if m2 is not None:
        found, _ = lint_manifest(bundle, m2, extra_files={file_})
        findings += found
    targets = [bundle / file_, readme_path, manifest_path]
    if lang:
        targets.append(bundle / "languages")
    findings = qualify(findings, SOURCE_PREFIX)
    findings += [symlink_finding(t.relative_to(root).as_posix())
                 for t in targets if unsafe_target(root, t)]
    if findings:
        finding_exit(findings)

    files = {n: read(bundle / n) for n in DiskSrc(bundle).names()
             if n.endswith(".md")}
    files[file_], files["README.md"] = std_text, readme_new
    actions = plan_views(root, MemSrc(files), SOURCE_PREFIX, m2, "", False)
    unwritable = [p for p in (readme_path, manifest_path,
                              *(a[1] for a in actions if a[0] == "write"))
                  if p.exists() and not os.access(p, os.W_OK)]
    if unwritable:
        finding_exit([f"{p.relative_to(root).as_posix()}: file is not writable; "
                      "fix: make it writable" for p in unwritable])
    journal, out = Journal(), io.StringIO()
    try:
        journal.put(bundle / file_, std_text)
        journal.put(readme_path, readme_new)
        journal.put(manifest_path, manifest_new)
        with contextlib.redirect_stdout(out):
            for kind_, p, arg in actions:
                if kind_ == "write":
                    journal.put(p, arg)
                elif kind_ == "link":
                    journal.link(p, arg)
                else:
                    run_actions(root, [(kind_, p, arg)])
                    continue
                print(f"{kind_}: {p.relative_to(root)}")
    except (OSError, SystemExit) as e:
        journal.rollback()
        finding_exit([f"{root.name}: cannot write the files ({e}); fix: "
                      "check permissions; nothing was changed"])
    print(f"created: standards/{file_}")
    print(f"registered: standards/README.md prefix {prefix}")
    print(f"registered: standards/bundle.toml {placement}")
    print(out.getvalue(), end="")
    print(NEXT_STEPS_STANDARD % file_)
    if skill is not None and skill not in {s for s, _, _ in m.skills}:
        print(f"  6. replace the description of skill {skill} in "
              "standards/bundle.toml")
    sys.exit(0)
