#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Check the packages of the project templates and of docs-site/: licences and known vulnerabilities.

Usage: python3 scripts/check-packages.py [--raw <new folder>]

It reads the lockfiles in templates/projects/ and docs-site/ and asks the registries. A licence must
stand in the table of SSC-007; one that needs a review, or that the table does not name,
needs an entry in scripts/package-reviews.toml. A vulnerability with a fix stops the
check from the severity `high` on, and also when nobody states the severity (SSC-019);
all others are warnings. With --raw, every answer is kept in the folder (SSC-018).

The script installs and runs no package. Exit codes: 0 no finding, 1 findings, 2 not
checked, for example without a network (SSC-020).

What it does not see (VER-056): the programs that a person installs beside a template
(.tool-versions, the toolchains of Rust and Zig), vulnerabilities of what CMake
downloads, because no registry lists them, what a Python build tool needs itself, and
licences of content inside a package that its metadata does not name (SSC-034).
"""
import argparse, fnmatch, hashlib, io, json, re, sys, tarfile, time, tomllib, zipfile
import urllib.error, urllib.parse, urllib.request
from collections import namedtuple
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ROOT / "templates" / "projects"
SITE = ROOT / "docs-site"
REVIEWS = ROOT / "scripts" / "package-reviews.toml"
TABLE = ROOT / "standards" / "software-supply-chain.md"
OSV = "https://osv-vulnerabilities.storage.googleapis.com"
MAX_BYTES = 200_000_000   # of one answer, and of one file in an archive
ALLOWED, REVIEW, OWNER, UNKNOWN = "SSC-008", "SSC-009", "SSC-010", "SSC-011"
ROWS = (ALLOWED, REVIEW, OWNER, UNKNOWN)   # from the best to the worst
BLOCKING = ("high", "critical", "unknown")
# Names that registries used before SPDX identifiers.
OLD_NAMES = {
    "MIT License": "MIT", "BSD License": "BSD-3-Clause", "Apache Software License": "Apache-2.0",
    "Mozilla Public License 2.0 (MPL 2.0)": "MPL-2.0",
    "Python Software Foundation License": "PSF-2.0"}

# source: npm, pypi, crates, go, or cmake. origin: the checksum of the lockfile, or a URL with one.
Package = namedtuple("Package", "source name version origin", defaults=("",))
Vulnerability = namedtuple("Vulnerability", "package id severity fixed")


class NotChecked(Exception):
    """The check could not be finished; that is no result about the packages."""


def plain(text):
    """The text on one line, with escapes for what is not printable: a registry or a lockfile
    could otherwise change what a terminal shows."""
    return "".join(c if c.isprintable() else ascii(c)[1:-1] for c in str(text))


# ---- the lockfiles

def read_pnpm(folder):
    found = set()
    for document in (folder / "pnpm-lock.yaml").read_text(encoding="utf-8").split("\n---\n"):
        block = re.search(r"^packages:\n(.*?)(?=^\S|\Z)", document, re.S | re.M)
        entries = re.findall(r"^  (\S.*):$", block.group(1), re.M) if block else []
        for entry in entries:
            match = re.fullmatch(r"'?((?:@[^@/']+/)?[^@/']+)@(\d[^'()/:]*)'?", entry)
            if not match:
                raise NotChecked(f"{folder.name}/pnpm-lock.yaml: cannot read {entry!r}")
            found.add(Package("npm", *match.groups()))
    return found


def read_uv(folder):
    found = set()
    for entry in tomllib.loads((folder / "uv.lock").read_text(encoding="utf-8"))["package"]:
        if entry["source"].get("registry") == "https://pypi.org/simple":
            found.add(Package("pypi", entry["name"], entry["version"]))
        elif "editable" not in entry["source"]:
            raise NotChecked(f"{folder.name}/uv.lock: {entry['name']} is not from PyPI")
    project = tomllib.loads((folder / "pyproject.toml").read_text(encoding="utf-8"))
    for need in project["build-system"]["requires"]:
        match = re.fullmatch(r"([A-Za-z0-9._-]+)==([0-9][^\s;,*]*)", need)
        if not match:
            raise NotChecked(f"{folder.name}/pyproject.toml: {need!r} has no exact version")
        found.add(Package("pypi", *match.groups()))
    return found


def read_cargo(folder):
    found = set()
    for entry in tomllib.loads((folder / "Cargo.lock").read_text(encoding="utf-8"))["package"]:
        if entry.get("source") == "registry+https://github.com/rust-lang/crates.io-index":
            found.add(Package("crates", entry["name"], entry["version"], entry["checksum"]))
        elif "source" in entry:
            raise NotChecked(f"{folder.name}/Cargo.lock: {entry['name']} is not from crates.io")
    return found


def read_go(folder):
    text = (folder / "go.mod").read_text(encoding="utf-8")
    if re.search(r"^replace\b", text, re.M):
        raise NotChecked(f"{folder.name}/go.mod: cannot check a module that is replaced")
    found = {Package("go", *m) for m in re.findall(
        r"^(?:require )?\s*([\w.-]+\.[\w-]+/\S+) (v\d\S*)", text, re.M)}
    toolchain = re.search(r"^toolchain go(\S+)$", text, re.M)
    if not toolchain:
        raise NotChecked(f"{folder.name}/go.mod: no line toolchain")
    return found | {Package("go", "stdlib", toolchain.group(1))}


def read_cmake(folder):
    path = folder / "cmake" / "dependencies.cmake"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    found = {Package("cmake", name, re.sub(r".*/v?|\.tar\.gz$", "", url), f"{url}#{sha}")
             for name, url, sha in re.findall(
                 r"FetchContent_Declare\((\S+)\s+URL (https://\S+\.tar\.gz)\s+"
                 r"URL_HASH SHA256=([0-9a-f]{64})", text)}
    declared = sum(len(re.findall(r"FetchContent_Declare\(|find_package\(", p.read_text()))
                   for p in [*folder.glob("CMakeLists.txt"), *folder.glob("cmake/*.cmake")])
    if declared != len(found):
        raise NotChecked(f"{folder.name}: a dependency of CMake without URL and SHA256")
    return found


def read_zig(folder):
    if ".dependencies = .{}," not in (folder / "build.zig.zon").read_text(encoding="utf-8"):
        raise NotChecked(f"{folder.name}/build.zig.zon: packages of Zig cannot be checked yet")
    return set()


def read_site(folder):
    """The packages of the documentation site: what builds it, and the theme, a Hugo module."""
    text = (folder / "go.mod").read_text(encoding="utf-8")
    modules = re.findall(r"^\s*(?:require\s+)?([\w.-]+\.[\w-]+/\S+) (v\d\S*)", text, re.M)
    if not modules or re.search(r"^\s*replace\b", text, re.M):
        raise NotChecked(f"{folder.name}/go.mod: no module, or one that is replaced")
    return read_pnpm(folder) | {Package("go", *m) for m in modules}


READERS = {"c": read_cmake, "cpp": read_cmake, "go": read_go, "python": read_uv,
           "rust": read_cargo, "typescript": read_pnpm, "web": read_pnpm, "zig": read_zig}


# ---- the registries

class Web:
    """Downloads, three attempts each; keeps every answer in `raw` if that is a folder."""

    def __init__(self, raw=None):
        self.raw = raw

    def get(self, url, body=None):
        request = urllib.request.Request(url, data=body, headers={  # noqa: S310 - only https, see the callers
            "User-Agent": "check-packages", "Content-Type": "application/json"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=60) as answer:  # noqa: S310 - as above
                    data = answer.read(MAX_BYTES + 1)
                break
            except OSError as error:   # also URLError, HTTPError, and a timeout
                code = getattr(error, "code", None)
                if attempt == 2 or (code and code < 500 and code != 429):
                    raise NotChecked(f"{url}: {error}") from None
                time.sleep(2 ** attempt)
        if len(data) > MAX_BYTES:
            raise NotChecked(f"{url}: the answer is too large")
        if self.raw:
            name = re.sub(r"[^A-Za-z0-9.@_-]+", "_", url.split("://", 1)[1])
            (self.raw / name[-200:]).write_bytes(data)
        return data

    def json(self, url, body=None):
        try:
            return json.loads(self.get(url, body))
        except ValueError:
            raise NotChecked(f"{url}: the answer is no JSON") from None


def verified(package, data, sha):
    if hashlib.sha256(data).hexdigest() != sha:
        raise NotChecked(f"{package.name} {package.version}: wrong checksum")
    return data


def from_tar(data, wanted):
    """The text of the first file whose path fits `wanted`; nothing is unpacked to disk."""
    with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as archive:
        for member in archive:
            if member.isfile() and re.fullmatch(wanted, member.name) and member.size < 10**6:
                return archive.extractfile(member).read().decode("utf-8", "replace")
    return ""


def licence_of_text(text):
    """The SPDX identifier of a licence text; "" for one that is not known here."""
    text = " ".join(text.split())
    if "Redistribution and use in source and binary forms" in text:
        return "BSD-3-Clause" if "Neither the name" in text else "BSD-2-Clause"
    if "Permission is hereby granted, free of charge" in text and "shall be included" in text:
        return "MIT"
    if "Apache License Version 2.0, January 2004" in text:
        return "Apache-2.0"
    return ""


def licence_npm(web, p):
    found = web.json(f"https://registry.npmjs.org/{urllib.parse.quote(p.name, safe='@')}"
                     f"/{p.version}").get("license")
    return found if isinstance(found, str) else ""


def licence_pypi(web, p):
    info = web.json(f"https://pypi.org/pypi/{p.name}/{p.version}/json")["info"]
    if info.get("license_expression"):
        return info["license_expression"]
    named = [c.split(" :: ")[-1] for c in info["classifiers"] if c.startswith("License :: ")]
    return " AND ".join(OLD_NAMES.get(n, n.replace(" ", "-")) for n in named)


def licence_crates(web, p):
    data = verified(p, web.get(f"https://static.crates.io/crates/{p.name}/{p.name}-"
                               f"{p.version}.crate"), p.origin)
    text = from_tar(data, r"[^/]+/Cargo\.toml")
    # Before Cargo knew SPDX expressions, a slash meant OR.
    return tomllib.loads(text)["package"].get("license", "").replace("/", " OR ")


def licence_go(web, p):
    if p.name == "stdlib":
        return "BSD-3-Clause"   # go.dev/LICENSE; the toolchain is no module with a file
    path = re.sub(r"[A-Z]", lambda m: "!" + m.group().lower(), p.name)
    data = web.get(f"https://proxy.golang.org/{path}/@v/{p.version}.zip")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for item in archive.infolist():
            if item.filename == f"{p.name}@{p.version}/LICENSE" and item.file_size < 10**6:
                return licence_of_text(archive.read(item).decode("utf-8", "replace"))
    return ""


def licence_cmake(web, p):
    url, sha = p.origin.split("#")
    return licence_of_text(from_tar(verified(p, web.get(url), sha), r"[^/]+/LICENSE(\.\w+)?"))


LICENCES = {"npm": licence_npm, "pypi": licence_pypi, "crates": licence_crates,
            "go": licence_go, "cmake": licence_cmake}


# ---- known vulnerabilities

def version_key(version):
    """The order of semantic versions: numbers, then a pre-release before its release."""
    core, _, pre = version.removeprefix("v").split("+")[0].partition("-")
    numbers = [int(n) for n in re.findall(r"\d+", core)]
    parts = [(0, int(x), "") if x.isdigit() else (1, 0, x) for x in pre.split(".")] if pre else []
    return (*(numbers + [0, 0, 0])[:3], not pre, parts)


def hit(affected, version):
    """(whether an entry of OSV means this version, whether a fix exists)."""
    key, fixed = version_key(version), False
    found = version.removeprefix("v") in affected.get("versions", [])
    for span in affected.get("ranges", []):
        if span["type"] not in ("SEMVER", "ECOSYSTEM"):
            continue
        inside = False
        # "0" is the start of all versions, before every pre-release of 0.0.0.
        events = [(version_key(at) if at != "0" else (-1,), kind)
                  for event in span["events"] for kind, at in event.items() if kind != "limit"]
        for at, kind in sorted(events):
            if kind == "introduced" and at <= key:
                inside = True
            elif (kind == "fixed" and at <= key) or (kind == "last_affected" and at < key):
                inside = False
            fixed = fixed or kind == "fixed"
        found = found or inside
    return found, fixed


def severity_of(entry):
    named = str(entry.get("database_specific", {}).get("severity", "")).lower()
    return named if named in ("low", "moderate", "medium", "high", "critical") else "unknown"


def from_osv(web, ecosystem, packages):
    """Every entry of a complete export that means one of the packages."""
    wanted, found = {}, []
    for p in packages:
        wanted.setdefault(p.name, []).append(p)
    with zipfile.ZipFile(io.BytesIO(web.get(f"{OSV}/{ecosystem}/all.zip"))) as archive:
        if len(archive.namelist()) < 100:
            raise NotChecked(f"{ecosystem}: the export of OSV is nearly empty")
        for name in archive.namelist():
            entry = json.loads(archive.read(name))
            if entry.get("withdrawn"):
                continue
            for affected in entry.get("affected", []):
                for p in wanted.get(affected.get("package", {}).get("name"), []):
                    means, fixed = hit(affected, p.version)
                    if means:
                        found.append(Vulnerability(p, entry["id"], severity_of(entry), fixed))
    return found


def vulnerable_npm(web, packages):
    asked = {}
    for p in packages:
        asked.setdefault(p.name, []).append(p.version)
    answer = web.json("https://registry.npmjs.org/-/npm/v1/security/advisories/bulk",
                      json.dumps(asked).encode())
    # An advisory names a range, not which of several locked versions it means: all are shown.
    return [Vulnerability(Package("npm", name, ", ".join(sorted(asked[name]))),
                          a["url"].rsplit("/", 1)[-1], a["severity"], "<" in a["vulnerable_versions"])
            for name, advisories in answer.items() for a in advisories]


def vulnerable_pypi(web, packages):
    found = []
    for p in packages:
        for v in web.json(f"https://pypi.org/pypi/{p.name}/{p.version}/json")["vulnerabilities"]:
            if not v.get("withdrawn"):
                try:
                    severity = severity_of(web.json(f"{OSV}/PyPI/{v['id']}.json"))
                except NotChecked:
                    severity = "unknown"
                found.append(Vulnerability(p, v["id"], severity, bool(v["fixed_in"])))
    return found


def vulnerabilities(web, packages):
    by = {source: sorted(p for p in packages if p.source == source) for source in LICENCES}
    return [*(vulnerable_npm(web, by["npm"]) if by["npm"] else []),
            *vulnerable_pypi(web, by["pypi"]),
            *(from_osv(web, "crates.io", by["crates"]) if by["crates"] else []),
            *(from_osv(web, "Go", by["go"]) if by["go"] else [])]


# ---- the licence table

def read_table():
    """{licence: row} of SSC-007, from the standard itself."""
    text, rows = TABLE.read_text(encoding="utf-8"), {}
    for row in (ALLOWED, REVIEW, OWNER):
        cells = re.search(rf"^\s*\| \*\*{row}\*\* \|[^|]*\|([^|]*)\|", text, re.M)
        if not cells:
            raise NotChecked(f"{TABLE.name}: no row {row}")
        # What follows a semicolon counts for fonts and media only.
        for word in re.findall(r"[A-Za-z0-9][\w.+-]*\d[\w.+-]*|\b(?:MIT|ISC|Zlib|Unlicense)\b",
                               cells.group(1).split(";")[0]):
            rows[word] = row
    return rows


def classify(expression, rows):
    """(row, licences that decide it) of an SPDX expression (SSC-033): the best of OR, the
    worst of AND."""
    tokens = re.findall(r"[()]|[^\s()]+", expression)

    def operand():
        token = tokens.pop(0) if tokens else ")"
        if token == "(":  # noqa: S105 - a part of a licence expression
            result = either()
            if not tokens or tokens.pop(0) != ")":
                raise ValueError
            return result
        if token in (")", "AND", "OR", "WITH"):
            raise ValueError
        if tokens and tokens[0] == "WITH":   # exceptions are not in the table
            token = " ".join([token, *(tokens.pop(0) for _ in range(2))])
        return ROWS.index(rows.get(token, UNKNOWN)), token

    def both():
        results = [operand()]
        while tokens and tokens[0] == "AND":
            tokens.pop(0)
            results.append(operand())
        worst = max(r[0] for r in results)
        return worst, " AND ".join(r[1] for r in results if r[0] == worst)

    def either():
        results = [both()]
        while tokens and tokens[0] == "OR":
            tokens.pop(0)
            results.append(both())
        return min(results, key=lambda r: r[0])

    try:
        row, licence = either()
        if tokens:
            raise ValueError
    except (ValueError, IndexError, RecursionError):
        return UNKNOWN, expression or "none"
    return ROWS[row], licence


def read_reviews():
    reviews = tomllib.loads(REVIEWS.read_text(encoding="utf-8")).get("review", [])
    for r in reviews:
        if set(r) != {"packages", "licence", "row", "date", "reason"} or r["row"] not in ROWS[:3]:
            raise NotChecked(f"{REVIEWS.name}: an entry needs packages, licence, row (one of "
                             f"{', '.join(ROWS[:3])}), date, and reason")
        if r["row"] == OWNER and "approved by" not in r["reason"]:
            raise NotChecked(f"{REVIEWS.name}: {OWNER} needs a reason with 'approved by'")
    return reviews


def judge_licences(licences, rows, reviews):
    """The findings about {package: expression}."""
    findings, used = [], set()
    for package, expression in sorted(licences.items()):
        row, licence = classify(expression, rows)
        if row == ALLOWED:
            continue
        fitting = [(i, pattern) for i, r in enumerate(reviews) for pattern in r["packages"]
                   if r["licence"] == licence and fnmatch.fnmatchcase(
                       f"{package.source}:{package.name}", pattern)
                   and (row == UNKNOWN or r["row"] == row)]
        used.update(fitting)
        if not fitting:
            findings.append(f"{package.source}:{package.name} {package.version}: licence {licence} "
                            f"({row}); fix: replace the package, or review it in {REVIEWS.name}")
    return findings + [f"{REVIEWS.name}: {pattern!r} with {r['licence']} fits no package; fix: "
                       "remove it" for i, r in enumerate(reviews) for pattern in r["packages"]
                       if (i, pattern) not in used]


def locked():
    """{language: its packages} for every template, and the documentation site."""
    languages = sorted(p.parent.name for p in PROJECTS.glob("*/template.toml"))
    if not languages or set(languages) - set(READERS):
        raise NotChecked(f"no reader for the lockfile of {sorted(set(languages) - set(READERS))}")
    return {**{language: READERS[language](PROJECTS / language) for language in languages},
            SITE.name: read_site(SITE)}


def check(web):
    """Prints the findings; returns (number of packages, number of findings)."""
    by_language = locked()
    packages = sorted(set().union(*by_language.values()))
    if not packages:
        raise NotChecked("no package is locked (VER-045)")
    rows, reviews = read_table(), read_reviews()
    with ThreadPoolExecutor(12) as pool:
        known = pool.submit(vulnerabilities, web, packages)
        licences = dict(zip(packages, pool.map(lambda p: LICENCES[p.source](web, p), packages)))
        known = known.result()
    findings = judge_licences(licences, rows, reviews)
    for v in sorted(set(known)):
        line = (f"{v.package.source}:{v.package.name} {v.package.version}: {v.id}, severity "
                f"{v.severity}, {'fixed in a newer version' if v.fixed else 'no fix yet'}")
        if v.fixed and v.severity in BLOCKING:
            findings.append(f"{line}; fix: update the lockfile")
        else:
            print(f"warning: {plain(line)}")
    for language, own in by_language.items():
        print(f"{language}: {len(own)} packages")
    for finding in findings:
        print(f"error: {plain(finding)}")
    return len(packages), len(findings)


def main(arguments):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--raw", type=Path, metavar="FOLDER")
    raw = parser.parse_args(arguments).raw
    try:
        if raw:
            raw.mkdir(parents=True)
        count, findings = check(Web(raw))
    except (NotChecked, OSError, KeyError, TypeError, ValueError, tarfile.TarError,
            zipfile.BadZipFile) as error:
        print(f"error: not checked: {type(error).__name__}: {plain(error)}")
        return 2
    print(f"packages: {count} checked, {findings} findings")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
