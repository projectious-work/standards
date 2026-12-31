#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Preview, build, check, and publish the documentation site in docs-site/.

    scripts/docs-site.py serve               live preview on http://localhost:1317/standards/
    scripts/docs-site.py build               production build into docs-site/public/
    scripts/docs-site.py check [--external]  build, then check pages and links
    scripts/docs-site.py deploy [--dry-run]  publish origin/main to the branch gh-pages

It needs Hugo, Go, Node.js, and pnpm (versions: docs-site/README.md). The version on the
pages is the newest release in CHANGELOG.md.

`deploy` builds in a clean checkout of its own. It takes the standards and the changelog from
the tag of the newest release, so that the site never shows an unreleased rule as valid
(DOC-065), and everything else from origin/main. It adds one generated commit to gh-pages and
never force-pushes; with --dry-run it pushes nothing. Never edit gh-pages by hand.

What `check` does not see (VER-056): whether a text is right, how a page looks, and, without
--external, links to other hosts.
"""
import argparse, os, re, shutil, subprocess, sys, tempfile, time
import urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPOSITORY = "https://github.com/projectious-work/standards"
SITE = "https://projectious-work.github.io/standards/"
PORT = 1317
RELEASED = ("standards", "CHANGELOG.md")   # taken from the tag of the release
REQUIRED = ("index.html", "404.html", "llms.txt", "sitemap.xml", "robots.txt", "index.json",
            "docs/index.html", "docs/getting-started/index.html", "docs/roadmap/index.html",
            "docs/security/index.html", "rules/index.html", "changelog/index.html",
            "search/index.html")


class Failed(Exception):
    """A finding, or a step that could not run."""


def run(*args, cwd=ROOT, env=None):
    """The output of a program; Failed with its output when it fails."""
    r = subprocess.run([str(a) for a in args], cwd=cwd, env=env, capture_output=True, text=True,
                       stdin=subprocess.DEVNULL)
    if r.returncode:
        raise Failed(f"{' '.join(map(str, args))}\n{(r.stdout + r.stderr)[-4000:]}")
    return r.stdout


def newest_release(changelog):
    found = re.search(r"^## \[(\d+\.\d+\.\d+)\] - \d{4}-\d\d-\d\d$", changelog, re.M)
    if not found:
        raise Failed("CHANGELOG.md names no release")
    return "v" + found.group(1)


def prepare(root):
    """Installs the locked packages; returns the environment for Hugo."""
    for tool in ("hugo", "go", "node", "pnpm"):
        if not shutil.which(tool):
            raise Failed(f"{tool} is missing; see docs-site/README.md")
    site = root / "docs-site"
    run("pnpm", "install", "--frozen-lockfile", cwd=site)
    version = newest_release((root / "CHANGELOG.md").read_text("utf-8"))
    return {**os.environ, "HUGO_PARAMS_VERSION": version,
            "PATH": f"{site / 'node_modules' / '.bin'}{os.pathsep}{os.environ['PATH']}"}


def build(root, target):
    environment = prepare(root)
    run("hugo", "--gc", "--minify", "--cleanDestinationDir", "--panicOnWarning",
        "--baseURL", SITE, "--destination", target, cwd=root / "docs-site", env=environment)
    (target / ".nojekyll").touch()
    return environment["HUGO_PARAMS_VERSION"]


class Page(HTMLParser):
    """The link targets, the ids, and whether there is a content security policy."""

    def __init__(self, text):
        super().__init__()
        self.links, self.ids, self.protected, self.titled = [], set(), False, False
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        self.ids.update(v for k, v in attrs if k in ("id", "name") and v)
        self.links += [v for k, v in attrs if k in ("href", "src") and v]
        self.titled = self.titled or tag == "title"
        if tag == "meta" and values.get("http-equiv", "").lower() in (
                "content-security-policy", "refresh"):
            self.protected = True


def findings(site, root):
    """(what is wrong with the built pages, the links to other hosts, number of links)."""
    pages = {p.relative_to(site).as_posix(): Page(p.read_text("utf-8"))
             for p in site.rglob("*.html")}
    wrong = {("missing", name): name for name in REQUIRED if not (site / name).is_file()}
    external, count = set(), 0
    base = urllib.parse.urlsplit(SITE)
    for name, page in sorted(pages.items()):
        if not page.protected:
            wrong["no content security policy", name] = name
        if not page.titled:
            wrong["no title", name] = name
        for link in page.links:
            count += 1
            url = urllib.parse.urlsplit(urllib.parse.urljoin(SITE + name, link))
            if url.scheme not in ("http", "https"):
                continue
            if url.netloc != base.netloc:
                problem = repository_link(url, root)
                if problem:
                    wrong.setdefault((problem, link), name)
                external.add(url._replace(fragment="").geturl())
                continue
            path = urllib.parse.unquote(url.path)
            if not path.startswith(base.path):   # another site of projectious.work
                external.add(url._replace(fragment="").geturl())
                continue
            target = path[len(base.path):]
            if not target or target.endswith("/"):
                target += "index.html"
            if not (site / target).is_file():
                wrong.setdefault(("no such page", link), name)
            elif url.fragment and target in pages and \
                    urllib.parse.unquote(url.fragment) not in pages[target].ids:
                wrong.setdefault(("no such section", link), name)
    lines = [f"{subject}: {problem}" + (f" (first on {name})" if name != subject else "")
             for (problem, subject), name in wrong.items()]
    return lines, sorted(external), count


def repository_link(url, root):
    """What is wrong with a link to a file of this repository; "" if nothing."""
    found = re.fullmatch(r"/projectious-work/standards/(?:blob|tree)/([^/]+)/(.+?)/?", url.path)
    if url.netloc != "github.com" or not found:
        return ""
    ref, path = found.group(1), urllib.parse.unquote(found.group(2))
    if ref == "main":
        return "" if (root / path).exists() else "no such file in this commit"
    if subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"refs/tags/{ref}"], cwd=ROOT,
                      capture_output=True).returncode:
        return f"this clone has no tag {ref}; run git fetch --tags origin"
    r = subprocess.run(["git", "cat-file", "-e", f"refs/tags/{ref}:{path}"], cwd=ROOT,
                       capture_output=True)
    return f"no such file in {ref}" if r.returncode else ""


def unreachable(links):
    """The links to other hosts that do not answer, after three attempts each."""
    def one(link):
        request = urllib.request.Request(link, headers={"User-Agent": "Mozilla/5.0 (link check)"})  # noqa: S310 - only http and https, see findings()
        for attempt in range(3):
            try:
                with urllib.request.urlopen(request, timeout=20):  # noqa: S310 - as above
                    return ""
            except OSError as error:   # also URLError, HTTPError, and a timeout
                code = getattr(error, "code", None)
                if code in (401, 403, 429):
                    return ""   # the host refuses programs; that says nothing about the page
                if attempt == 2 or code in (404, 410):
                    return f"{link}: {error}"
                time.sleep(2 ** attempt)
    with ThreadPoolExecutor(8) as pool:
        return [problem for problem in pool.map(one, links) if problem]


def check(root, target, others=False):
    """Builds and checks the site; returns (version, number of pages, number of links)."""
    version = build(root, target)
    wrong, external, count = findings(target, root)
    if others:
        # A page of this site or repository that is not published yet cannot answer.
        wrong += unreachable([e for e in external if not e.startswith(REPOSITORY)])
    if wrong:
        raise Failed(f"{len(wrong)} findings\n" + "\n".join(wrong[:60]))
    return version, len(list(target.rglob("*.html"))), count


def serve():
    environment = prepare(ROOT)
    return subprocess.run(["hugo", "server", "--port", str(PORT), "--baseURL",
                           f"http://localhost:{PORT}/standards/"],
                          cwd=ROOT / "docs-site", env=environment).returncode


def commit_of(site, source, version, parent):
    """A commit with exactly the files of the site, made without touching the checkout."""
    with tempfile.TemporaryDirectory() as tmp:
        env = {**os.environ, "GIT_INDEX_FILE": str(Path(tmp, "index"))}
        folder = run("git", "rev-parse", "--absolute-git-dir").strip()
        run("git", f"--git-dir={folder}", f"--work-tree={site}", "add", "--all", "--force", ".",
            cwd=site, env=env)
        tree = run("git", "write-tree", env=env).strip()
    if parent and tree == run("git", "rev-parse", f"{parent}^{{tree}}").strip():
        return None
    hugo = " ".join(run("hugo", "version").split()[:2])
    return run("git", "commit-tree", tree, *(["-p", parent] if parent else []),
               "-m", f"docs: deploy {source[:12]}",
               "-m", f"Source: {REPOSITORY}/commit/{source}\nStandards: {version}\n"
                     f"Generator: {hugo}").strip()


def deploy(dry_run):
    run("git", "fetch", "--quiet", "--tags", "origin", "main")
    source = run("git", "rev-parse", "HEAD" if dry_run else "FETCH_HEAD").strip()
    with tempfile.TemporaryDirectory() as tmp:
        root, site = Path(tmp, "source"), Path(tmp, "site")
        run("git", "worktree", "add", "--quiet", "--detach", root, source)
        try:
            version = newest_release((root / "CHANGELOG.md").read_text("utf-8"))
            try:
                run("git", "checkout", "--quiet", f"refs/tags/{version}", "--", *RELEASED, cwd=root)
            except Failed as e:
                raise Failed(f"{version} has no tag; publish the release first\n{e}") from None
            version, pages, links = check(root, site)
        finally:
            run("git", "worktree", "remove", "--force", root)
        exists = run("git", "ls-remote", "origin", "refs/heads/gh-pages").split()
        if exists:
            run("git", "fetch", "--quiet", "origin", "refs/heads/gh-pages")
        commit = commit_of(site, source, version, exists[0] if exists else None)
    if not commit:
        return "gh-pages already has this content"
    size = f"{version}, {pages} pages, {links} links, source {source[:12]}"
    if dry_run:
        return f"dry run passed, nothing was pushed: {size}"
    run("git", "push", "origin", f"{commit}:refs/heads/gh-pages")
    probe(("", "docs/getting-started/", "rules/", "changelog/", "llms.txt"), source, commit)
    return f"published at {SITE}: {size}"


def probe(paths, source, commit):
    """Waits until GitHub Pages answers for the main pages, for at most three minutes."""
    end = time.monotonic() + 180
    for path in paths:
        while True:
            try:
                with urllib.request.urlopen(SITE + path, timeout=20):  # noqa: S310 - a fixed https address
                    break
            except OSError as error:
                if time.monotonic() > end:
                    raise Failed(
                        f"gh-pages is pushed ({commit[:12]}, source {source[:12]}), but {SITE}{path} does "
                        f"not answer: {error}\nOpen {REPOSITORY}/settings/pages and choose the branch "
                        "gh-pages and the folder / (root)") from None
                time.sleep(10)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                     epilog="docs-site/README.md explains the steps.")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("serve", help="live preview")
    commands.add_parser("build", help="production build into docs-site/public/")
    commands.add_parser("check", help="build, then check pages and links").add_argument(
        "--external", action="store_true", help="also ask other hosts; needs a network")
    commands.add_parser("deploy", help="publish origin/main to gh-pages").add_argument(
        "--dry-run", action="store_true", help="build the commit of HEAD, push nothing")
    args = parser.parse_args()
    public = ROOT / "docs-site" / "public"
    try:
        if args.command == "serve":
            return serve()
        if args.command == "build":
            print(f"built {build(ROOT, public)} into {public}")
        elif args.command == "check":
            print("docs-site: {} ok, {} pages, {} links checked".format(
                *check(ROOT, public, args.external)))
        else:
            print(f"docs-site: {deploy(args.dry_run)}")
    except Failed as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
