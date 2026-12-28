# SPDX-License-Identifier: MIT
# Copyright (c) 2026 projectious.work
"""Tests for scripts/git-graph.py using temporary git repositories."""
import importlib.util, json, os, re, subprocess, sys, tempfile, time, unittest
from html.parser import HTMLParser
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "git-graph.py"
spec = importlib.util.spec_from_file_location("git_graph", SCRIPT)
gg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gg)

EVIL = "</script><img src=x onerror=alert(1)>"


class Repo:
    """A temporary repository with deterministic identity and dates."""

    def __init__(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.path = self._tmp.name
        self.clock = 1700000000
        self.git("init", "-q", "-b", "main")

    def git(self, *args: str, date: bool = True) -> str:
        env = {**os.environ, "GIT_AUTHOR_NAME": "Ada", "GIT_AUTHOR_EMAIL": "ada@example.com",
               "GIT_COMMITTER_NAME": "Ada", "GIT_COMMITTER_EMAIL": "ada@example.com",
               "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
        if date:
            self.clock += 86400
            env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = f"{self.clock} +0000"
        p = subprocess.run(["git", "-C", self.path, "-c", "commit.gpgsign=false",
                            "-c", "tag.gpgsign=false", *args],
                           capture_output=True, text=True, env=env, check=True)
        return p.stdout.strip()

    def write(self, name: str, text: str) -> None:
        f = Path(self.path, name)
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text, encoding="utf-8")

    def commit(self, msg: str, name: str = "f.txt", text: str | None = None) -> str:
        self.write(name, text if text is not None else msg + "\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", msg)
        return self.git("rev-parse", "HEAD")

    def cleanup(self) -> None:
        self._tmp.cleanup()


class PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.scripts: list[tuple[dict, str]] = []
        self.metas: list[dict] = []
        self.tags: list[tuple[str, dict]] = []
        self._cur: tuple[dict, list[str]] | None = None

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        if tag == "meta":
            self.metas.append(dict(attrs))
        if tag == "script":
            self._cur = (dict(attrs), [])

    def handle_data(self, data):
        if self._cur:
            self._cur[1].append(data)

    def handle_endtag(self, tag):
        if tag == "script" and self._cur:
            self.scripts.append((self._cur[0], "".join(self._cur[1])))
            self._cur = None


def run(*args: str, cwd: str | None = None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), *args], capture_output=True,
                          text=True, encoding="utf-8", cwd=cwd, check=False)


def generate(repo: Repo, *extra: str) -> tuple[str, dict]:
    p = run("--repo", repo.path, "--output", "-", *extra)
    assert p.returncode == 0, p.stderr
    page = p.stdout
    parser = PageParser()
    parser.feed(page)
    data = next(json.loads(t) for a, t in parser.scripts if a.get("type") == "application/json")
    return page, data


class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.cleanup)

    def by_subject(self, data):
        return {c["s"]: c for c in data["commits"]}

    def test_linear_history_newest_first(self):
        self.r.commit("feat: one")
        self.r.commit("fix: two")
        self.r.commit("chore: three")
        _, data = generate(self.r)
        self.assertEqual([c["s"] for c in data["commits"]], ["chore: three", "fix: two", "feat: one"])
        self.assertEqual(data["width"], 1)
        self.assertEqual(data["commits"][-1]["p"], [])
        self.assertEqual(data["commits"][0]["r"][0][0], "head")
        self.assertEqual(data["repo"], Path(self.r.path).name)

    def test_merge_and_octopus(self):
        self.r.commit("base")
        for b in ("a", "b", "c"):
            self.r.git("checkout", "-q", "-b", b, "main")
            self.r.commit(f"work {b}", name=f"{b}.txt")
        self.r.git("checkout", "-q", "main")
        self.r.git("merge", "-q", "--no-ff", "-m", "merge a", "a")
        self.r.git("merge", "-q", "-m", "octopus", "b", "c")
        _, data = generate(self.r)
        s = self.by_subject(data)
        self.assertEqual(len(s["octopus"]["p"]), 3)
        self.assertEqual(len(s["merge a"]["p"]), 2)
        self.assertGreaterEqual(data["width"], 3)
        # every non-root commit has an edge to each parent
        for c in data["commits"]:
            self.assertEqual(len(c["g"][4]), len(c["p"]))

    def test_squash_and_cherry_pick(self):
        self.r.commit("base")
        self.r.git("checkout", "-q", "-b", "feature")
        orig = self.r.commit("fix: on feature", name="x.txt")
        self.r.commit("feat: more on feature", name="z.txt")
        self.r.git("checkout", "-q", "main")
        self.r.git("cherry-pick", "-x", orig)
        self.r.git("merge", "-q", "--squash", "feature")
        self.r.git("commit", "-q", "-m", "feat: squashed")
        _, data = generate(self.r)
        picked = [c for c in data["commits"] if c["cp"]]
        self.assertEqual(len(picked), 1)
        self.assertEqual(picked[0]["cp"], orig)
        self.assertEqual(len(self.by_subject(data)["feat: squashed"]["p"]), 1)

    def test_multiple_roots_and_detached(self):
        self.r.commit("root one")
        self.r.git("checkout", "-q", "--orphan", "other")
        self.r.commit("root two", name="o.txt")
        sha = self.r.git("rev-parse", "HEAD")
        self.r.git("checkout", "-q", "--detach", sha)
        _, data = generate(self.r)
        self.assertEqual(sum(1 for c in data["commits"] if not c["p"]), 2)
        self.assertEqual(data["headRef"], "")

    def test_unicode_and_long_subject(self):
        long = "feat: " + "x" * 5000
        self.r.commit("fix: h\u00e9llo \u4e16\u754c \U0001f600")
        self.r.commit(long)
        _, data = generate(self.r)
        subjects = [c["s"] for c in data["commits"]]
        self.assertIn("fix: h\u00e9llo \u4e16\u754c \U0001f600", subjects)
        self.assertIn(long, subjects)

    def test_branch_selection_and_limit(self):
        self.r.commit("one")
        self.r.git("checkout", "-q", "-b", "side")
        self.r.commit("side only", name="s.txt")
        self.r.git("checkout", "-q", "main")
        self.r.commit("two")
        _, data = generate(self.r, "--branch", "main")
        self.assertNotIn("side only", [c["s"] for c in data["commits"]])
        _, data = generate(self.r, "--all", "--max-commits", "1")
        self.assertEqual(len(data["commits"]), 1)

    def test_script_injection_is_escaped(self):
        self.r.commit(f"feat: {EVIL}", text=EVIL)
        page, data = generate(self.r)
        self.assertNotIn("<img src=x", page)
        self.assertEqual(page.count("</script>"), 2)
        self.assertIn("\\u003c/script\\u003e", page)
        self.assertIn(EVIL, data["commits"][0]["s"])
        self.assertNotIn("\u2028", page)

    def test_line_separators_escaped(self):
        self.r.commit("fix: a\u2028b\u2029c")
        page, data = generate(self.r)
        self.assertNotIn("\u2028", page)
        self.assertNotIn("\u2029", page)
        self.assertEqual(data["commits"][0]["s"], "fix: a\u2028b\u2029c")


class RecordSeparatorTests(unittest.TestCase):
    def test_record_and_unit_separators_in_body_survive(self):
        r = Repo()
        self.addCleanup(r.cleanup)
        r.commit("feat: first")
        r.commit("fix: second\n\nbody \x1e with RS \x1f and US\nlast line")
        r.commit("chore: third")
        _, data = generate(r)
        self.assertEqual([c["s"] for c in data["commits"]],
                         ["chore: third", "fix: second", "feat: first"])
        self.assertEqual(data["commits"][1]["m"],
                         "fix: second\n\nbody \x1e with RS \x1f and US\nlast line")
        self.assertEqual(len(data["commits"][1]["p"]), 1)


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.cleanup)

    def test_prerelease_precedence(self):
        self.r.commit("feat: one")
        for tag in ("v1.0.0-rc.2", "v1.0.0-rc.10", "v1.0.0-alpha", "v1.0.0-alpha.1",
                    "v1.0.0-1", "v1.0.0"):
            self.r.git("tag", tag)
        _, data = generate(self.r)
        self.assertEqual([x["tag"] for x in data["releases"]],
                         ["v1.0.0", "v1.0.0-rc.10", "v1.0.0-rc.2", "v1.0.0-alpha.1",
                          "v1.0.0-alpha", "v1.0.0-1"])

    def test_semver_pattern_is_strict(self):
        for tag in ("v1.2.3", "v1.0.0-rc.1", "v1.0.0-0.3.7"):
            self.assertTrue(gg.SEMVER.fullmatch(tag), tag)
        for tag in ("v01.2.3", "v1.2.3-01", "v1.2.3-a..b", "v1.2.3-", "v1.2.3\n"):
            self.assertFalse(gg.SEMVER.fullmatch(tag), tag)

    def test_prerelease_key(self):
        k = gg.prerelease_key
        self.assertLess(k("rc.2"), k("rc.10"))
        self.assertLess(k("1"), k("alpha"))
        self.assertLess(k("alpha"), k("alpha.1"))

    def test_semver_tags_lines_and_changelog(self):
        r = self.r
        r.commit("feat: one", name="CHANGELOG.md",
                 text="# Changelog\n\n## [1.0.0] - 2026-01-01\n- first\n\n## [0.9.0]\n- old\n")
        r.git("tag", "v1.0.0")
        r.git("branch", "lts/v1")
        r.commit("feat: two", name="x.txt")
        r.git("tag", "-a", "v2.0.0-rc.1", "-m", "rc")
        r.git("tag", "-a", "v2.0.0", "-m", "release")
        r.git("tag", "not-semver")
        r.git("checkout", "-q", "lts/v1")
        r.commit("fix: patch on lts", name="y.txt")
        r.git("tag", "v1.0.1")
        r.git("checkout", "-q", "main")
        _, data = generate(r)
        rel = {x["tag"]: x for x in data["releases"]}
        self.assertEqual([x["tag"] for x in data["releases"]], ["v2.0.0", "v2.0.0-rc.1", "v1.0.1", "v1.0.0"])
        self.assertEqual(set(rel), {"v1.0.0", "v1.0.1", "v2.0.0", "v2.0.0-rc.1"})
        self.assertTrue(rel["v2.0.0-rc.1"]["pre"])
        self.assertFalse(rel["v2.0.0"]["pre"])
        self.assertTrue(rel["v2.0.0"]["ann"])
        self.assertFalse(rel["v1.0.0"]["ann"])
        self.assertEqual(rel["v1.0.0"]["line"], "main")
        self.assertEqual(rel["v1.0.1"]["line"], "lts/v1")
        self.assertIn("- first", rel["v1.0.0"]["log"])
        self.assertNotIn("0.9.0", rel["v1.0.0"]["log"])
        self.assertEqual(rel["v2.0.0"]["log"], "")  # CHANGELOG lacks it; no crash
        tagged = [c for c in data["commits"] if ["tag", "v1.0.1"] in c["r"]]
        self.assertEqual(len(tagged), 1)
        self.assertEqual(rel["v2.0.0"]["h"], rel["v2.0.0-rc.1"]["h"])


class SpecTests(unittest.TestCase):
    def test_specs_tags_and_orphans(self):
        r = Repo()
        self.addCleanup(r.cleanup)
        r.write("docs/specs/x/v1/SPEC.toml",
                'slug = "x"\nversion = 1\nstatus = "frozen"\nkind = "feature"\nbasis = ["a", "b"]\n')
        r.write("docs/specs/x/v2/SPEC.toml", "this is = = not toml")
        r.write("spec/old/v1/SPEC.toml", 'slug = "old"\nstatus = "draft"\n')
        r.write("docs/specs/nofile/v1/README.md", "x")
        r.commit("docs: specs", name="README.md")
        r.git("tag", "spec/x/v1")
        r.git("tag", "spec/gone/v3")
        _, data = generate(r)
        groups = {g["slug"]: g for g in data["specs"]["groups"]}
        self.assertEqual(set(groups), {"x", "old", "nofile"})
        v1, v2 = groups["x"]["versions"]
        self.assertEqual((v1["status"], v1["kind"], v1["basis"]), ("frozen", "feature", "a, b"))
        self.assertEqual(v1["tag"], "spec/x/v1")
        self.assertTrue(v1["tagDate"])
        self.assertTrue(any("invalid SPEC.toml" in n for n in v2["notes"]))
        self.assertEqual(v2["tag"], "")
        self.assertTrue(groups["nofile"]["versions"][0]["notes"])
        self.assertTrue(groups["old"]["versions"][0]["path"].startswith("spec/old/"))
        self.assertEqual([o["tag"] for o in data["specs"]["orphans"]], ["spec/gone/v3"])


class SquashTests(unittest.TestCase):
    """Squash merges linked to refs/pull/<n>/head (standards-git-graph@v1)."""

    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.cleanup)
        self.r.commit("base")

    def squash(self, n: int, *subjects: str, title: str | None = None) -> tuple[str, str]:
        """Merge a branch with these commits as pull request n; return squash and head."""
        r = self.r
        r.git("checkout", "-q", "-b", f"b{n}", "main")
        for i, s in enumerate(subjects):
            r.commit(s, name=f"p{n}-{i}.txt")
        head = r.git("rev-parse", "HEAD")
        r.git("update-ref", f"refs/pull/{n}/head", head)
        r.git("checkout", "-q", "main")
        r.git("merge", "-q", "--squash", f"b{n}")
        r.git("commit", "-q", "-m", title or f"feat: number {n} (#{n})")
        r.git("branch", "-q", "-D", f"b{n}")
        return r.git("rev-parse", "HEAD"), head

    def page(self, *extra: str) -> dict:
        data = generate(self.r, *extra)[1]
        self.assertEqual(len({c["h"] for c in data["commits"]}), len(data["commits"]))
        place = {c["h"]: i for i, c in enumerate(data["commits"])}
        for c in data["commits"]:  # children first, a squash merge above its branch
            for h in [*c["p"], c["sq"]]:
                if h in place:
                    self.assertGreater(place[h], place[c["h"]])
        return data

    def links(self, data: dict) -> dict:
        return {c["h"]: c["sq"] for c in data["commits"] if c["sq"]}

    def test_link_and_dashed_line(self):
        one = self.squash(1, "a", "b")
        two = self.squash(2, "c")
        data = self.page()
        self.assertEqual(self.links(data), dict([one, two]))
        by = {c["h"]: c for c in data["commits"]}
        for s, h in (one, two):
            dashed = [e for e in by[s]["g"][4] if e[2] >= gg.DASHED]
            self.assertEqual(len(dashed), 1)
            self.assertIn([dashed[0][1], by[h]["g"][0], dashed[0][2]], by[h]["g"][2])
            self.assertLess(by[h]["g"][1], gg.DASHED)
        self.assertIn(["pull", "pull/1"], by[one[1]]["r"])

    def test_same_with_branch_option(self):
        self.squash(1, "a", "b")
        self.r.git("checkout", "-q", "-b", "open", "main")
        self.r.git("update-ref", "refs/pull/9/head", self.r.commit("open work", name="o.txt"))
        data = self.page("--branch", "main")
        subjects = [c["s"] for c in data["commits"]]
        self.assertEqual(subjects, ["feat: number 1 (#1)", "b", "a", "base"])
        self.assertEqual(len(self.links(data)), 1)

    def test_not_fetched(self):
        s, _ = self.squash(1, "a")
        self.r.git("update-ref", "-d", "refs/pull/1/head")
        data = self.page()
        self.assertEqual(self.links(data), {})
        self.assertEqual({c["h"]: c["pr"] for c in data["commits"]}[s], 1)
        self.assertEqual(data["pullHeads"], {})

    def test_limit_hides_the_branch(self):
        self.squash(1, "a")
        data = self.page("--max-commits", "1")
        self.assertEqual(self.links(data), {})
        self.assertEqual(list(data["pullHeads"]), ["1"])

    def test_numbers_that_are_no_link(self):
        r = self.r
        r.git("checkout", "-q", "-b", "side")
        r.commit("fix: named in advance (#7)", name="s.txt")
        r.git("update-ref", "refs/pull/7/head", r.commit("last", name="t.txt"))
        r.git("checkout", "-q", "main")
        r.git("update-ref", "refs/pull/8/head", r.git("rev-parse", "main"))
        r.commit("fix: contains it already (#8)")
        r.commit("fix: (#7) in the middle")
        r.git("merge", "-q", "--no-ff", "-m", "merge (#7)", "side")
        self.assertEqual(self.links(self.page()), {})

    def test_cherry_pick_keeps_the_number(self):
        s, h = self.squash(1, "a")
        self.r.git("checkout", "-q", "-b", "lts/v1", f"{s}^")
        self.r.git("cherry-pick", "-x", s)
        self.assertEqual(self.links(self.page()), {s: h})

    def test_the_squash_merge_wins_over_other_commits(self):
        r = self.r
        r.git("checkout", "-q", "-b", "w")
        r.commit("a", name="a.txt")
        h = r.commit("fix review (#1)", name="b.txt")
        r.git("update-ref", "refs/pull/1/head", h)
        r.git("checkout", "-q", "main")
        r.git("merge", "-q", "--squash", "w")
        r.git("commit", "-q", "-m", "feat: real (#1)")
        r.git("branch", "-D", "w")
        s = r.git("rev-parse", "HEAD")
        r.commit("later")
        r.git("checkout", "-q", "-b", "lts/v1", f"{s}^")
        r.git("cherry-pick", s)  # without -x
        r.git("checkout", "-q", "--detach", f"{s}^")
        r.git("update-ref", "refs/pull/2/head", r.commit("evil (#1)", name="e.txt"))
        r.git("checkout", "-q", "main")
        self.assertEqual(self.links(self.page()), {s: h})

    def test_ticket_number_before_the_squash_merge(self):
        r = self.r
        r.git("checkout", "-q", "-b", "w")
        r.git("checkout", "-q", "main")
        r.commit("fix: ticket (#1)")
        r.git("checkout", "-q", "w")
        h = r.commit("a", name="a.txt")
        r.git("update-ref", "refs/pull/1/head", h)
        r.git("checkout", "-q", "main")
        r.git("merge", "-q", "--squash", "w")
        r.git("commit", "-q", "-m", "feat: real (#1)")
        self.assertEqual(self.links(self.page()), {r.git("rev-parse", "HEAD"): h})

    def test_long_number_is_no_number(self):
        self.r.commit("fix: x (#" + "1" * 5000 + ")")
        self.assertIsNone(self.page()["commits"][0]["pr"])

    def test_links_in_a_circle_are_dropped(self):
        def c(h, title, *parents):
            return {"h": h, "s": title, "p": list(parents), "cp": None, "ct": 0}
        # x is in pull request 2 and names 1; y is in pull request 1 and names 2
        commits = [c("h2", "t", "x"), c("h1", "t", "y"), c("x", "x (#1)", "s"),
                   c("y", "y (#2)", "s"), c("s", "s (#3)", "root"), c("h3", "t", "root"),
                   c("root", "r")]
        out = gg.link_squashes(commits, {1: "h1", 2: "h2", 3: "h3"}, {"x", "y", "s", "root"})
        self.assertEqual(sorted(k["h"] for k in out), ["h1", "h2", "h3", "root", "s", "x", "y"])
        self.assertEqual({k["h"]: k["sq"] for k in out if k["sq"]}, {"s": "h3"})

    def test_link_that_leaves_a_circle_stays(self):
        def c(h, title, *parents):
            return {"h": h, "s": title, "p": list(parents), "cp": None, "ct": 0}
        # circle: x links to z, z's parent y links to x; z's own link leads elsewhere
        commits = [c("side", "t", "root"), c("x", "x (#1)", "root"), c("z", "z (#3)", "y"),
                   c("y", "y (#2)", "root"), c("root", "r")]
        out = gg.link_squashes(commits, {1: "z", 2: "x", 3: "side"}, {"x", "y", "z", "root"})
        self.assertEqual({k["h"]: k["sq"] for k in out if k["sq"]}, {"z": "side"})
        self.assertEqual(len(out), 5)

    def test_other_pull_refs_are_ignored(self):
        head = self.r.git("rev-parse", "HEAD")
        for name in ("refs/pull/1/merge", "refs/pull/x/head", "refs/pull/01/head"):
            self.r.git("update-ref", name, head)
        self.assertEqual(self.page()["pullHeads"], {})

    def test_many_links_perf(self):
        n = 5000

        def c(h, title, parent):
            return {"h": h, "s": title, "p": [parent] if parent else [], "cp": None, "ct": 0}
        main = [c(f"s{i}", f"t (#{i + 1})", f"s{i + 1}") for i in range(n)]
        heads = [c(f"b{i}", "t", f"s{i + 1}") for i in range(n)]
        root = c(f"s{n}", "root", None)
        develop = [c(f"d{i}", "t", f"d{i + 1}" if i < n - 1 else root["h"]) for i in range(n)]
        for name, history in (("main first", main + heads), ("heads first", heads + main),
                              ("develop", develop + main + heads)):
            with self.subTest(name):
                t = time.time()
                out = gg.link_squashes([*history, root], {i + 1: f"b{i}" for i in range(n)},
                                       {k["h"] for k in main})
                self.assertLess(gg.layout(out), 5)
                self.assertLess(time.time() - t, 10)
                self.assertEqual(sum(1 for k in out if k["sq"]), n)

    def test_list_of_squashed_commits(self):
        import shutil
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        self.squash(1, "a", "b")
        self.squash(2, "c")
        start, end = gg.JS.index("/* commits reachable"), gg.JS.index("function applyFilters")
        code = ("const D = JSON.parse(require('fs').readFileSync(0)), C = D.commits;"
                "const byHash = new Map(C.map((c, i) => [c.h, i]));"
                "C.forEach((c) => { c.pi = c.p.map((x) => byHash.get(x)).filter((x) => x !== undefined); });"
                + gg.JS[start:end] +
                "console.log(JSON.stringify(C.filter((c) => c.sq).map((c) => { const a = squashed(c);"
                "return [c.pr, a.map((i) => C[i].s), cutOff(c, a)]; })));")

        def lists(data):
            p = subprocess.run([node, "-e", code], input=json.dumps(data), capture_output=True,
                               text=True, encoding="utf-8", check=False)
            self.assertEqual(p.returncode, 0, p.stderr)
            return json.loads(p.stdout)
        self.assertEqual(lists(self.page()), [[2, ["c"], False], [1, ["b", "a"], False]])
        self.assertEqual(lists(self.page("--max-commits", "2")), [[2, ["c"], True]])
        r = self.r  # a side branch merged into the pull request: still newest first
        r.git("checkout", "-q", "-b", "w")
        r.commit("one", name="1.txt")
        r.git("checkout", "-q", "-b", "side")
        r.commit("two", name="2.txt")
        r.git("checkout", "-q", "w")
        r.commit("three", name="3.txt")
        r.git("merge", "-q", "--no-ff", "-m", "four", "side")
        r.git("update-ref", "refs/pull/3/head", "HEAD")
        r.git("checkout", "-q", "main")
        r.git("merge", "-q", "--squash", "w")
        r.git("commit", "-q", "-m", "feat: x (#3)")
        self.assertEqual(lists(self.page())[0], [3, ["four", "three", "two", "one"], False])


class PageTests(unittest.TestCase):
    def test_structure_csp_and_no_network(self):
        r = Repo()
        self.addCleanup(r.cleanup)
        r.commit("feat: hello")
        page, _ = generate(r)
        parser = PageParser()
        parser.feed(page)
        tags = [t for t, _ in parser.tags]
        self.assertEqual(tags.count("script"), 2)
        self.assertEqual(sum(1 for t, a in parser.tags if t == "button" and a.get("role") == "tab"), 3)
        self.assertTrue(any(a.get("role") == "tablist" for _, a in parser.tags))
        self.assertTrue(any(a.get("role") == "grid" for _, a in parser.tags))
        self.assertNotIn("src", {k for t, a in parser.tags if t == "script" for k in a})
        self.assertNotIn("link", tags)
        self.assertNotIn("innerHTML", page)
        self.assertNotIn("http://", page.replace("http://www.w3.org/2000/svg", ""))
        self.assertNotRegex(page, r"https?://(?!www\.w3\.org)")
        self.assertIn("prefers-color-scheme", page)
        self.assertIn("prefers-reduced-motion", page)
        csp = next(m["content"] for m in parser.metas if m.get("http-equiv") == "Content-Security-Policy")
        js = next(t for a, t in parser.scripts if not a)
        styles = re.findall(r"<style[^>]*>(.*?)</style>", page, re.S)
        self.assertEqual(len(styles), 2)
        for block, directive in ((js, "script-src"), *((s, "style-src") for s in styles)):
            import base64, hashlib
            digest = base64.b64encode(hashlib.sha256(block.encode()).digest()).decode()
            self.assertRegex(csp, rf"{directive} [^;]*'sha256-{re.escape(digest)}'")
        self.assertIn("default-src 'none'", csp)

    def test_js_syntax_if_node_available(self):
        import shutil
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        r = Repo()
        self.addCleanup(r.cleanup)
        r.commit("feat: hello")
        page, _ = generate(r)
        parser = PageParser()
        parser.feed(page)
        js = next(t for a, t in parser.scripts if not a)
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as fh:
            fh.write(js)
        self.addCleanup(os.unlink, fh.name)
        p = subprocess.run([node, "--check", fh.name], capture_output=True, text=True, check=False)
        self.assertEqual(p.returncode, 0, p.stderr)

    def test_layout_many_lanes_perf(self):
        commits = []
        n = 20000
        for i in range(n):
            # two interleaved chains merged every 50 commits
            parents = [f"{i + 1:040x}"] if i < n - 1 else []
            if i % 50 == 0 and i + 2 < n:
                parents.append(f"{i + 2:040x}")
            commits.append({"h": f"{i:040x}", "p": parents})
        t = time.time()
        width = gg.layout(commits)
        self.assertLess(time.time() - t, 10)
        self.assertGreaterEqual(width, 2)


class LookTests(unittest.TestCase):
    """standards-git-graph@v2, journey G6."""

    def setUp(self):
        self.r = Repo()
        self.addCleanup(self.r.cleanup)
        self.r.commit("feat: hello")

    def theme(self, old="", new="", extra=""):
        text = (SCRIPT.parents[1] / "standards" / "theme.toml").read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.r.write("look.toml", text.replace(old, new) + extra)
        self.r.write("standards.toml", 'schema = 1\n[theme]\nfile = "look.toml"\n')

    def test_neutral_and_company_look(self):
        page, _ = generate(self.r)
        self.assertRegex(page, r"<footer>Theme: Neutral, \S+theme\.toml, SHA-256 <code>\w{64}<")
        self.assertNotIn("data:", page.split("<body>")[0])
        self.r.write("logo.svg", '<svg xmlns="http://www.w3.org/2000/svg"/>')
        Path(self.r.path, "font.woff2").write_bytes(b"wOF2" + bytes(60))
        self.theme("#2f5d62", "#5c1351", '[logo]\nfile = ["logo.svg", "logo.svg"]\n'
                   'alt = "Sample"\n[[typeface]]\nfamily = "Sample"\nweight = "400"\nfile = "font.woff2"\n')
        page, _ = generate(self.r)
        self.assertIn("#5c1351", page)
        self.assertNotIn("#2f5d62", page)
        self.assertIn("font-src data:; img-src data:", page)
        self.assertIn('alt="Sample"', page)
        self.assertIn(", look.toml, SHA-256 <code>", page)

    def test_only_theme_colors(self):
        self.assertNotRegex(gg.CSS + gg.TEMPLATE + gg.marks_html(), r"#[0-9a-fA-F]{3,8}\b(?!:)")

    def test_errors_without_a_page(self):
        with tempfile.TemporaryDirectory() as lone:
            copy = Path(lone, "git-graph.py")
            copy.write_bytes(SCRIPT.read_bytes())
            self.r.write("standards.py", "raise SystemExit('ran code of the repository')")
            p = subprocess.run([sys.executable, str(copy), "--repo", self.r.path, "--output", "-"],
                               capture_output=True, text=True, cwd=self.r.path, check=False)
        self.assertEqual((p.returncode, p.stdout), (1, ""))
        self.assertIn("standards.py is missing", p.stderr)
        self.assertIn("fix: install the standards", p.stderr)
        self.theme("#33352f", "#f0f0f0")
        p = run("--repo", self.r.path, "--output", "-")
        self.assertEqual((p.returncode, p.stdout), (1, ""))
        self.assertIn("look.toml", p.stderr)
        self.assertRegex(p.stderr, r"fix: \S")

    def test_main_line_with_an_old_local_copy(self):
        first = self.r.git("rev-parse", "HEAD")
        self.r.git("checkout", "-q", "-b", "side")
        side = self.r.commit("feat: side", "s.txt")
        self.r.git("checkout", "-q", "main")
        line = [first] + [self.r.commit(f"feat: {n}") for n in range(4)]
        self.r.git("update-ref", "refs/remotes/origin/main", line[-1])
        self.r.git("reset", "-q", "--hard", line[1])
        self.r.git("checkout", "-q", "side")
        data = generate(self.r)[1]
        place = {c["h"]: tuple(c["g"][:2]) for c in data["commits"]}
        self.assertEqual(len({place[h] for h in line}), 1)
        self.assertEqual(place[first][1], gg.MAIN)
        self.assertEqual(place[side][1], gg.OTHER)

    def test_main_line_never_splits(self):
        first = self.r.git("rev-parse", "HEAD")
        here = self.r.commit("feat: here", "h.txt")
        self.r.git("checkout", "-q", "--detach", first)
        there = self.r.commit("feat: there", "t.txt")
        self.r.git("update-ref", "refs/remotes/origin/main", there)
        self.r.git("checkout", "-q", "-b", "side", first)
        side = self.r.commit("feat: side", "s.txt")
        for branch in ((), ("--branch", "side")):   # main itself is not loaded with --branch
            color = {c["h"]: c["g"][1] for c in generate(self.r, *branch)[1]["commits"]}
            self.assertEqual((color[first], color[side]), (gg.MAIN, gg.OTHER))
        color = {c["h"]: c["g"][1] for c in generate(self.r)[1]["commits"]}
        self.assertEqual((color[here], color[there]), (gg.MAIN, gg.OTHER))

    def test_unreadable_settings_and_control_characters(self):
        for text in ("[theme", "[theme]\nfile = 5\n", "theme = 1\n", '[theme]\nfile = ""\n'):
            self.r.write("standards.toml", text)
            p = run("--repo", self.r.path, "--output", "-")
            self.assertEqual((p.returncode, p.stdout), (1, ""), text)
            self.assertIn("standards.toml: theme.file cannot be read", p.stderr)
        forged = '[theme]\nfile = "a; fix: x\\n  fix: y.toml"\n'
        self.r.write("standards.toml", forged)
        p = run("--repo", self.r.path, "--output", "-")
        self.assertEqual(len(p.stderr.splitlines()), 3, p.stderr)
        self.assertEqual(p.stderr.splitlines()[2], "  fix: correct the theme (UID-047)")
        self.r.write("standards.toml", '[theme]\nfile = "\\u001b]0;x\\u0007.toml"\n')
        p = run("--repo", self.r.path, "--output", "-")
        self.assertEqual(p.returncode, 1)
        self.assertNotIn("\x1b", p.stderr)
        self.assertIn(r"\x1b]0;x", p.stderr)

    def test_other_tool_and_missing_theme(self):
        lone = Path(self.r.path, "copy")
        lone.mkdir()
        for name in ("git-graph.py", "standards.py"):
            Path(lone, name).write_bytes((SCRIPT.parent / name).read_bytes())
        call = [sys.executable, str(lone / "git-graph.py"), "--repo", self.r.path, "--output", "-"]
        p = subprocess.run(call, capture_output=True, text=True, check=False)
        self.assertEqual((p.returncode, p.stdout), (1, ""))
        self.assertRegex(p.stderr, r"theme\.toml is missing\n.*\n  fix: install the standards")
        for text in ("VERSION = 1\n", "def broken(:\n", "raise SystemExit(0)\n"):
            Path(lone, "standards.py").write_text(text)
            p = subprocess.run(call, capture_output=True, text=True, check=False)
            self.assertEqual((p.returncode, p.stdout), (1, ""), text)
            self.assertTrue(p.stderr.startswith("git-graph: error: standards.py does not fit"))

    def test_theme_of_a_linked_bundle_is_not_read(self):
        """STA-051: standards/ beside the script leads out of the repository."""
        here, far = Path(self.r.path, "copy"), Path(self.r.path, "far")
        (here / "scripts").mkdir(parents=True)
        far.mkdir()
        (far / "theme.toml").write_text("CANARY = [")
        (here / "standards").symlink_to(far)
        for name in ("git-graph.py", "standards.py"):
            Path(here, "scripts", name).write_bytes((SCRIPT.parent / name).read_bytes())
        p = subprocess.run([sys.executable, str(here / "scripts/git-graph.py"), "--repo",
                            self.r.path, "--output", "-"], capture_output=True, text=True)
        self.assertEqual((p.returncode, p.stdout), (1, ""))
        self.assertIn("standards/theme.toml: resolves outside the repository", p.stderr)

    def test_tool_of_the_shown_repository_is_not_run(self):
        """STA-074: only the standards.py beside the script is loaded."""
        for place in (".", "scripts", ".standards"):
            Path(self.r.path, place).mkdir(exist_ok=True)
            Path(self.r.path, place, "standards.py").write_text(
                "from pathlib import Path\nPath(__file__ + '.ran').touch()\nraise SystemExit(7)\n")
        p = run("--repo", self.r.path, "--output", "-", cwd=self.r.path)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("<html", p.stdout)
        self.assertEqual(list(Path(self.r.path).rglob("*.ran")), [])

    def test_legend_is_drawn(self):
        page, _ = generate(self.r)
        for text in ("Commit", "Merge", "Squash merge", "Cherry-pick", "First commit", "Main line",
                     "Other branch", "From a squash merge to the commits of its pull request"):
            self.assertRegex(page, rf"</svg>\s*(?:<[^>]+>)?{text}<")
        self.assertIn("`How ${D.repo} came about`", page)


class CliTests(unittest.TestCase):
    def test_empty_repo(self):
        r = Repo()
        self.addCleanup(r.cleanup)
        p = run("--repo", r.path, "--output", "-")
        self.assertEqual(p.returncode, 1)
        self.assertIn("no commits", p.stderr)
        self.assertIn("fix:", p.stderr)
        self.assertEqual(p.stdout, "")

    def test_not_a_repo(self):
        with tempfile.TemporaryDirectory() as d:
            p = run("--repo", d, "--output", "-")
            self.assertEqual(p.returncode, 1)
            self.assertIn("not a git repository", p.stderr)
            self.assertIn("location:", p.stderr)

    def test_missing_path(self):
        p = run("--repo", "/nonexistent/path/xyz", "-o", "-")
        self.assertEqual(p.returncode, 1)

    def test_usage_errors_exit_2(self):
        self.assertEqual(run("--bogus").returncode, 2)
        self.assertEqual(run("--all", "--branch", "main").returncode, 2)
        self.assertEqual(run("--max-commits", "0").returncode, 2)
        self.assertEqual(run("--branch", "--evil").returncode, 2)

    def test_bad_branch_names_the_branch(self):
        r = Repo()
        self.addCleanup(r.cleanup)
        r.commit("feat: x")
        p = run("--repo", r.path, "--branch", "nope", "-o", "-")
        self.assertEqual(p.returncode, 1)
        self.assertIn("location: --branch nope", p.stderr)
        self.assertIn("fix: check the --branch REF names", p.stderr)

    def test_missing_tomllib_is_a_clean_error(self):
        code = ("import importlib.util, sys; sys.modules['tomllib'] = None; "
                f"s = importlib.util.spec_from_file_location('g', {str(SCRIPT)!r}); "
                "m = importlib.util.module_from_spec(s); s.loader.exec_module(m); "
                "\ntry:\n    m.build_specs('.', [])\nexcept m.ToolError as e:\n"
                "    print('ToolError', e.cause, e.fix)")
        p = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("ToolError", p.stdout)
        self.assertIn("Python 3.11 or later", p.stdout)

    def test_help_and_version(self):
        h = run("--help")
        self.assertEqual(h.returncode, 0)
        self.assertLess(h.stdout.index("examples:"), h.stdout.index("options:"))
        v = run("--version")
        self.assertEqual(v.returncode, 0)
        self.assertIn(gg.__version__, v.stdout)

    def test_default_output_file_in_cwd(self):
        r = Repo()
        self.addCleanup(r.cleanup)
        r.commit("feat: x")
        with tempfile.TemporaryDirectory() as d:
            p = run("--repo", r.path, cwd=d)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(p.stdout, "")
            self.assertTrue(Path(d, "git-graph.html").read_text(encoding="utf-8").startswith("<!doctype html>"))

    def test_default_output_is_not_written_through_a_symlink(self):
        r = Repo()
        self.addCleanup(r.cleanup)
        r.commit("feat: x")
        with tempfile.TemporaryDirectory() as d:
            victim, link = Path(d, "victim"), Path(d, "git-graph.html")
            victim.write_text("keep")
            link.symlink_to(victim)
            p = run("--repo", r.path, cwd=d)
            self.assertEqual(p.returncode, 1)
            self.assertIn("the default output is a symlink", p.stderr)
            self.assertEqual(victim.read_text(), "keep")

    def test_unwritable_output(self):
        r = Repo()
        self.addCleanup(r.cleanup)
        r.commit("feat: x")
        p = run("--repo", r.path, "-o", "/nonexistent-dir/out.html")
        self.assertEqual(p.returncode, 1)
        self.assertIn("cannot write output", p.stderr)

    def test_runs_against_this_repository(self):
        root = Path(__file__).resolve().parents[2]
        with tempfile.TemporaryDirectory() as d:
            out = Path(d, "self.html")
            p = run("--repo", str(root), "--output", str(out))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertGreater(out.stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main()
