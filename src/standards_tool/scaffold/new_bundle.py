# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""The new-bundle command."""
import os, re, sys
from pathlib import Path

from ..bundle import MemSrc, parse_manifest, require_manifest
from ..foundation import (
    SOURCE_PREFIX, SYMLINK_CAUSE, SYMLINK_FIX, TEMPLATES, fail, finding_exit, qualify,
    shown, usage_error,
)
from ..views import expected_outputs, link_dest
from .journal import Journal
from .options import parse_options
from .texts import (
    NAME_RE, PLACEHOLDER_SOURCE, TEXT_MAX, md_escape, one_line, render, toml_escape,
)

NEW_BUNDLE_SKILLS = [
    ("s-specification-chain",
     "Specification chain and idea intake. Use for ideas, roadmap items, "
     "concepts, architecture, features, and where their files live. Not for "
     "branches or releases (s-git-and-releases) or tests (s-verification).",
     "specification-chain.md"),
    ("s-git-and-releases",
     "Git workflow and releases. Use for branch names, commit messages, "
     "merge approval, release tags, and release gates. Not for test layers "
     "(s-verification) or specifications (s-specification-chain).",
     "git-and-releases.md"),
    ("s-verification",
     "Verification and release gates. Use for test layers, local gates, and "
     "pull-request proof. Not for branches or tags (s-git-and-releases).",
     "verification.md"),
]

META_STANDARD = "standard-design.md"   # the meta-standard a new bundle copies

BUNDLE_SCHEMAS = ("bundle-v1.schema.json", "repository-settings-v1.schema.json",
                  "roadmap-v1.schema.json")

NEXT_STEPS_BUNDLE = """\
next steps:
  1. cd %s
  2. run: python3 scripts/standards.py sync --check   (lists the open items)
  3. resolve each {{decide: ...}} placeholder
  4. fill the skeleton standards, following the %s skill
  5. run: python3 scripts/standards.py sync --check --release"""


def bundle_manifest_text(name, owner, src):
    """The manifest of a new bundle: values of the source manifest where the
    new bundle shares them (catalog, limits, the procedure skill)."""
    proc = next((p for p in src.procedures if p[2] == META_STANDARD), None)
    if proc is None:
        fail(f"standards/bundle.toml: no procedure for {META_STANDARD}; fix: "
             "declare it in the manifest of the standards repository")
    q = toml_escape
    marker = name.upper().replace("-", "_") + "_STANDARDS"
    lim = src.limits
    out = ["schema = 1", "", "[bundle]", f'name = "{q(name)}"',
           f'title = "{q("Standards of " + owner)}"', f'owner = "{q(owner)}"',
           f'source = "{PLACEHOLDER_SOURCE}"', f'marker = "{marker}"',
           f'generator = "{q(name)}/standards"', "", "[anchors]",
           f'catalog = "{q(src.catalog)}"', "", "[limits]",
           f'always_on_words = {lim["always_on_words"]}',
           f'description_words = {lim["description_words"]}',
           f'briefing_words = {lim["briefing_words"]}',
           f'long_briefing_words = {lim["long_briefing_words"]}',
           "long_briefing = []", ""]
    for skill, desc, file_ in NEW_BUNDLE_SKILLS:
        out += ["[[skill]]", f'name = "{skill}"', f'description = "{q(desc)}"',
                f'files = ["{file_}"]', ""]
    _, desc, file_, section, sub = proc
    out += ["[[procedure]]", f'name = "{q(proc[0])}"',
            f'description = "{q(desc)}"', f'file = "{q(file_)}"',
            f'section = "{q(section)}"']
    if sub is not None:
        out.append(f'subsection = "{q(sub)}"')
    return "\n".join(out) + "\n"


def depersonalize(schema_text, owner):
    """A schema copied into a new bundle: its `$id` names no repository and
    its title no owner."""
    text = re.sub(r'"\$id": "[^"]*/([^"/]+)"', r'"$id": "\1"', schema_text)
    return text.replace(owner + " ", "")


def cmd_new_bundle(root, rest):
    opts, operands = parse_options("new-bundle", rest, {"--name", "--owner"})
    if not operands:
        usage_error("new-bundle: <dir> is required")
    if len(operands) > 1:
        usage_error(f"new-bundle: unexpected operand {shown(operands[1])}")
    for o in ("--name", "--owner"):
        if o not in opts:
            usage_error(f"new-bundle: {o} is required")
    name, owner, arg = opts["--name"], opts["--owner"], operands[0]
    d = Path(os.path.abspath(arg))
    findings = []
    if os.path.islink(d):
        findings.append(f"{shown(arg)}: {SYMLINK_CAUSE}; fix: {SYMLINK_FIX}")
    if not d.parent.is_dir():
        findings.append(f"{shown(arg)}: parent directory does not exist; fix: "
                        "create it first")
    else:
        real, here = d.parent.resolve() / d.name, root.resolve()
        if real == here or here in real.parents or real in here.parents:
            findings.append(f"{shown(arg)}: directory is inside or contains the "
                            "standards repository; fix: use a directory outside it")
    if d.exists() and not os.path.islink(d) and (not d.is_dir()
                                                  or any(d.iterdir())):
        findings.append(f"{shown(arg)}: directory is not empty; fix: use a new "
                        "or empty directory")
    if not NAME_RE.fullmatch(name):
        findings.append(f"--name {shown(name)}: does not match [a-z][a-z0-9-]*; "
                        "fix: use lower-case letters, digits, and hyphens")
    if not one_line(owner):
        findings.append("--owner: owner must be one non-empty line of at most "
                        f"{TEXT_MAX} characters; fix: shorten or correct it")
    if findings:
        finding_exit(findings)
    src_bundle = root / "standards"
    src = require_manifest(src_bundle, SOURCE_PREFIX)

    files = {}   # relative path -> bytes
    def need(path):
        if not path.is_file():
            fail(f"{path.relative_to(root).as_posix()}: file not found; fix: run "
                 "from a complete checkout of the standards repository")
        return path.read_bytes()
    marker = name.upper().replace("-", "_") + "_STANDARDS"
    values = {"name": name, "title": md_escape("Standards of " + owner),
              "owner": md_escape(owner), "marker": marker,
              "upstream_source": src.source,
              "upstream_owner": md_escape(src.owner)}
    tdir = root / TEMPLATES / "bundle"
    if not tdir.is_dir():
        fail(f"{TEMPLATES}/bundle: directory not found; fix: run from a "
             "checkout of the standards repository")
    for p in sorted(tdir.iterdir()):
        if p.is_file() and not p.is_symlink():
            files[f"{TEMPLATES}/bundle/{p.name}"] = p.read_bytes()
    kdir = root / TEMPLATES / "standards"
    for p in sorted(kdir.glob("*.md")) if kdir.is_dir() else []:
        if p.is_file() and not p.is_symlink():
            files[f"{TEMPLATES}/standards/{p.name}"] = p.read_bytes()
    for f in ("specification-chain.md", "git-and-releases.md", "verification.md",
              "README.md"):
        text = need(tdir / f).decode("utf-8")
        files[f"standards/{f}"] = render(text, values).encode("utf-8")
    for f in ("standards.toml", "ATTRIBUTION.md", "CHANGELOG.md"):
        files[f] = render(need(tdir / f).decode("utf-8"), values).encode("utf-8")
    for f in (META_STANDARD, "review-parts.toml", "theme.toml"):   # the page of spec-page
        files[f"standards/{f}"] = need(src_bundle / f)
    for f in BUNDLE_SCHEMAS:
        raw = need(src_bundle / "schemas" / f)
        files[f"standards/schemas/{f}"] = (
            raw if f == "bundle-v1.schema.json" else
            depersonalize(raw.decode("utf-8"), src.owner).encode("utf-8"))
    files["standards/bundle.toml"] = bundle_manifest_text(name, owner, src).encode()
    files["scripts/standards.py"] = Path(__file__).read_bytes()
    files["LICENSE-CODE"] = need(root / "LICENSE-CODE")

    m, found = parse_manifest(files["standards/bundle.toml"].decode(),
                              files["standards/schemas/bundle-v1.schema.json"].decode())
    if m is None:
        finding_exit(qualify(found, SOURCE_PREFIX))
    mem = MemSrc({n[len("standards/"):]: b.decode("utf-8")
                  for n, b in files.items()
                  if n.startswith("standards/") and n.endswith(".md")})
    target = d.parent.resolve() / d.name
    views = expected_outputs(target, mem, SOURCE_PREFIX, m, "", False)
    for p, text in views.items():
        files[p.relative_to(target).as_posix()] = text.encode("utf-8")
    links = {f".claude/skills/{s}": link_dest(s) for s in m.skill_names()}
    paths = sorted(set(files) | set(links))

    journal = Journal()
    try:
        if not d.exists():
            d.mkdir()
            journal.dirs.append(d)
        if d.resolve() != target:
            raise OSError("the directory changed while it was prepared")
        for path in paths:
            if path in links:
                journal.link(target / path, links[path])
            else:
                journal.put(target / path, files[path])
    except OSError as e:
        journal.rollback()
        finding_exit([f"{shown(arg)}: cannot write the bundle ({e}); fix: check "
                      "the directory; nothing was kept"])
    for path in paths:
        print(f"created: {path}")
    proc_name = next(p[0] for p in src.procedures if p[2] == META_STANDARD)
    print(NEXT_STEPS_BUNDLE % (shown(arg), proc_name))
    sys.exit(0)
