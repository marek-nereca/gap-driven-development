#!/usr/bin/env python3
"""assertion_guard.py — report test assertions that a change removed or altered.

Part of gap-driven development (GDD). /gdd:specimplement runs it after each task,
/gdd:specclose on the PR diff. Python 3 standard library only.

It diffs the test files between a git base ref and the working tree (uncommitted
changes included) and classifies every removed assertion line:

  rename-only  the same assertion is still there, only a moved / renamed symbol
               differs: dotted qualifiers before a call or a Capitalised name are
               ignored (`repo.crop_path(x)` -> `crop_path(x)`, `a.b.f(` -> `c.f(`),
               and a plain identifier may change when the old one no longer occurs
               anywhere in the working tree (`git grep -w`)
  moved        the identical assertion was added elsewhere in the diff
  changed      an assertion in the same hunk replaced it with different content
  removed      no counterpart at all

Exit 0 when nothing is `changed` / `removed` (after `--allow`), 1 otherwise,
2 on usage or git errors.

Usage:
  assertion_guard.py [--base REF] [--repo DIR] [--glob G ...] [--allow FILE:LINE ...]
                     [--assert-pattern REGEX ...] [--json] [--verbose]
  assertion_guard.py --self-test
"""
from __future__ import annotations

import argparse
import difflib
import json
import re
import subprocess
import sys
from dataclasses import asdict, dataclass, field
from typing import Callable, Iterable

DEFAULT_GLOBS = (
    # Python
    "tests/**", "**/tests/**", "test/**", "**/test/**",
    "**/test_*.py", "**/*_test.py", "**/conftest.py",
    # JavaScript / TypeScript
    "**/__tests__/**", "**/*.test.*", "**/*.spec.*",
    # Java / Kotlin
    "**/src/test/**", "**/*Test.java", "**/*Tests.java", "**/*Test.kt", "**/*Tests.kt",
    # C#
    "**/*.Tests/**", "**/*Tests/**", "**/*Tests.cs", "**/*Test.cs",
    # Go / Rust
    "**/*_test.go", "**/tests/*.rs",
)

ASSERTION_PATTERNS = (
    r"\bassert\w*\b",            # assert, assertEqual, assertThat, assertThrows, assert_eq!
    r"\bAssert\.",               # C# / NUnit / JUnit static Assert.
    r"\bexpect\s*\(",            # Jest / Vitest / Chai / Playwright
    r"\bpytest\.(raises|warns|approx|fail)\b",
    r"\bself\.(fail\w*)\s*\(",   # unittest self.fail*
    r"\.should\b|\bshould[A-Z]\w*|\bshould\w*\s*\(|\.Should\w*\s*\(",  # should.js, Kotest, FluentAssertions
    r"\bverify\s*\(",            # Mockito verify(...)
    r"^\s*\.(to|not)\w*\s*\(",   # continuation line of a chained expect(...)
)

COMMENT_PREFIXES = ("#", "//", "/*", "*", "--")
IDENT = re.compile(r"[A-Za-z_]\w*")
TOKEN = re.compile(r"[A-Za-z_]\w*|\d+(?:\.\d+)?|\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*'|\S")
# a dotted chain whose last segment is called or Capitalised: drop the qualifiers
QUALIFIED = re.compile(r"\b(?:[A-Za-z_]\w*\s*\.\s*)+([A-Za-z_]\w*\s*\(|[A-Z]\w*)")
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


@dataclass
class Line:
    path: str
    number: int
    text: str


@dataclass
class Hunk:
    old_path: str
    new_path: str
    removed: list[Line] = field(default_factory=list)
    added: list[Line] = field(default_factory=list)


@dataclass
class Finding:
    kind: str          # rename-only | moved | changed | removed
    file: str
    line: int
    old: str
    new: str = ""
    new_location: str = ""
    allowed: bool = False

    @property
    def location(self) -> str:
        return f"{self.file}:{self.line}"


# --------------------------------------------------------------------------- globs

def glob_to_regex(pattern: str) -> re.Pattern[str]:
    out, i = [], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append(r"(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(r".*")
            i += 2
        elif pattern[i] == "*":
            out.append(r"[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append(r"[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    return re.compile("^" + "".join(out) + "$")


def matches_any(path: str, globs: Iterable[re.Pattern[str]]) -> bool:
    return any(g.match(path) for g in globs)


# --------------------------------------------------------------------- diff parsing

def parse_diff(diff_text: str) -> list[Hunk]:
    hunks: list[Hunk] = []
    old_path = new_path = ""
    current: Hunk | None = None
    old_no = new_no = 0
    for raw in diff_text.splitlines():
        if raw.startswith("diff --git "):
            current = None
            old_path = new_path = ""
            continue
        if raw.startswith("--- "):
            old_path = _strip_prefix(raw[4:])
            continue
        if raw.startswith("+++ "):
            new_path = _strip_prefix(raw[4:])
            continue
        m = HUNK.match(raw)
        if m:
            old_no, new_no = int(m.group(1)), int(m.group(3))
            current = Hunk(old_path or new_path, new_path or old_path)
            hunks.append(current)
            continue
        if current is None or raw.startswith("\\"):
            continue
        if raw.startswith("-"):
            current.removed.append(Line(current.old_path, old_no, raw[1:]))
            old_no += 1
        elif raw.startswith("+"):
            current.added.append(Line(current.new_path, new_no, raw[1:]))
            new_no += 1
        else:
            old_no += 1
            new_no += 1
    return hunks


def _strip_prefix(path: str) -> str:
    path = path.strip().split("\t")[0]
    if path == "/dev/null":
        return ""
    return path[2:] if path[:2] in ("a/", "b/") else path


# ------------------------------------------------------------------ classification

class Classifier:
    def __init__(self, patterns: Iterable[str], symbol_gone: Callable[[str], bool]):
        self.patterns = [re.compile(p) for p in patterns]
        self.symbol_gone = symbol_gone

    def is_assertion(self, text: str) -> bool:
        stripped = text.strip()
        if not stripped or stripped.startswith(COMMENT_PREFIXES):
            return False
        return any(p.search(text) for p in self.patterns)

    @staticmethod
    def normalise(text: str) -> list[str]:
        return TOKEN.findall(QUALIFIED.sub(r"\1", text.strip()))

    def rename_only(self, old: str, new: str) -> bool:
        a, b = self.normalise(old), self.normalise(new)
        if a == b:
            return True
        if len(a) != len(b):
            return False
        for x, y in zip(a, b):
            if x == y:
                continue
            if not (IDENT.fullmatch(x) and IDENT.fullmatch(y)):
                return False
            if not self.symbol_gone(x):
                return False
        return True

    def classify(self, hunks: list[Hunk]) -> list[Finding]:
        added_pool: dict[str, list[Line]] = {}
        for h in hunks:
            for ln in h.added:
                if self.is_assertion(ln.text):
                    added_pool.setdefault(" ".join(self.normalise(ln.text)), []).append(ln)

        findings: list[Finding] = []
        for h in hunks:
            used: set[int] = set()
            for ln in h.removed:
                if not self.is_assertion(ln.text):
                    continue
                findings.append(self._classify_line(ln, h, used, added_pool))
        return findings

    def _classify_line(self, ln: Line, h: Hunk, used: set[int],
                       pool: dict[str, list[Line]]) -> Finding:
        old = ln.text.strip()
        candidates = [(i, a) for i, a in enumerate(h.added)
                      if i not in used and self.is_assertion(a.text)]
        for i, a in candidates:
            if self.rename_only(ln.text, a.text):
                used.add(i)
                _take(pool, " ".join(self.normalise(a.text)), a)
                kind = "moved" if old == a.text.strip() and a.path != ln.path else "rename-only"
                return Finding(kind, ln.path, ln.number, old, a.text.strip(), f"{a.path}:{a.number}")
        key = " ".join(self.normalise(ln.text))
        elsewhere = pool.get(key)
        if elsewhere:
            a = elsewhere.pop(0)
            return Finding("moved", ln.path, ln.number, old, a.text.strip(), f"{a.path}:{a.number}")
        if candidates:
            i, a = max(candidates, key=lambda c: difflib.SequenceMatcher(None, old, c[1].text.strip()).ratio())
            used.add(i)
            return Finding("changed", ln.path, ln.number, old, a.text.strip(), f"{a.path}:{a.number}")
        return Finding("removed", ln.path, ln.number, old)


def _take(pool: dict[str, list[Line]], key: str, line: Line) -> None:
    lines = pool.get(key, [])
    if line in lines:
        lines.remove(line)


# --------------------------------------------------------------------------- git

def git(repo: str, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)}: {proc.stderr.strip()}")
    return proc


def default_base(repo: str) -> str:
    candidates = []
    head = git(repo, "symbolic-ref", "-q", "--short", "refs/remotes/origin/HEAD", check=False)
    if head.returncode == 0 and head.stdout.strip():
        candidates.append(head.stdout.strip())
    candidates += ["origin/main", "origin/master", "main", "master", "origin/develop", "develop"]
    for ref in candidates:
        if git(repo, "rev-parse", "-q", "--verify", ref + "^{commit}", check=False).returncode == 0:
            mb = git(repo, "merge-base", "HEAD", ref, check=False)
            if mb.returncode == 0:
                return mb.stdout.strip()
    raise RuntimeError("no default branch found; pass --base <ref>")


def changed_test_files(repo: str, base: str, globs: list[re.Pattern[str]]) -> list[str]:
    out = git(repo, "diff", "--name-status", "-M", "--no-ext-diff", base).stdout
    paths: list[str] = []
    for row in out.splitlines():
        parts = row.split("\t")
        for p in parts[1:]:
            if matches_any(p, globs) and p not in paths:
                paths.append(p)
    return paths


def symbol_gone_in(repo: str) -> Callable[[str], bool]:
    cache: dict[str, bool] = {}

    def gone(name: str) -> bool:
        if name not in cache:
            proc = git(repo, "grep", "-q", "-w", "-I", "-e", name, check=False)
            cache[name] = proc.returncode == 1
        return cache[name]
    return gone


# -------------------------------------------------------------------------- report

def apply_allow(findings: list[Finding], allow: list[str]) -> None:
    allowed = set(allow)
    for f in findings:
        if f.location in allowed:
            f.allowed = True


def failing(findings: list[Finding]) -> list[Finding]:
    return [f for f in findings if f.kind in ("changed", "removed") and not f.allowed]


def summary(findings: list[Finding]) -> dict[str, int]:
    counts = {k: 0 for k in ("changed", "removed", "rename-only", "moved", "allowed")}
    for f in findings:
        counts["allowed" if f.allowed else f.kind] += 1
    return counts


def render_text(base: str, files: list[str], findings: list[Finding], verbose: bool) -> str:
    lines = [f"assertion_guard: base {base[:12]}, {len(files)} test file(s) changed"]
    order = {"changed": 0, "removed": 1, "rename-only": 2, "moved": 3}
    for f in sorted(findings, key=lambda f: (f.allowed, order[f.kind], f.file, f.line)):
        if f.kind in ("rename-only", "moved") and not verbose:
            continue
        tag = f.kind.upper() + (" (allowed)" if f.allowed else "")
        lines.append(f"{tag:<20} {f.location}")
        lines.append(f"    - {f.old}")
        if f.new:
            lines.append(f"    + {f.new}    [{f.new_location}]")
    s = summary(findings)
    status = "FAIL" if failing(findings) else "OK"
    lines.append("summary: " + ", ".join(f"{v} {k}" for k, v in s.items()) + f" -> {status}")
    if not verbose and (s["rename-only"] or s["moved"]):
        lines.append("(rename-only / moved lines hidden; --verbose shows them)")
    return "\n".join(lines)


def run(args: argparse.Namespace) -> int:
    repo = args.repo
    try:
        base = args.base or default_base(repo)
        globs = [glob_to_regex(g) for g in (args.glob or DEFAULT_GLOBS)]
        files = changed_test_files(repo, base, globs)
        diff = git(repo, "diff", "-U0", "-M", "--no-color", "--no-ext-diff", base, "--", *files).stdout if files else ""
    except RuntimeError as exc:
        print(f"assertion_guard: {exc}", file=sys.stderr)
        return 2
    classifier = Classifier(list(ASSERTION_PATTERNS) + list(args.assert_pattern or []), symbol_gone_in(repo))
    findings = classifier.classify(parse_diff(diff))
    apply_allow(findings, args.allow or [])
    ok = not failing(findings)
    if args.json:
        print(json.dumps({"base": base, "files": files, "ok": ok, "summary": summary(findings),
                          "findings": [asdict(f) | {"location": f.location} for f in findings]}, indent=2))
    else:
        print(render_text(base, files, findings, args.verbose))
    return 0 if ok else 1


# ------------------------------------------------------------------------ self-test

SELF_TEST_DIFF = """\
diff --git a/tests/test_store.py b/tests/test_store.py
--- a/tests/test_store.py
+++ b/tests/test_store.py
@@ -10,3 +10,3 @@ def test_crop():
-    assert repo.crop_path(x) == "a/b"
+    assert crop_path(x) == "a/b"
@@ -20 +20 @@
-    assert a.b.f(1) == 2
+    assert c.f(1) == 2
@@ -30 +30 @@
-    assert total(items) == 3
+    assert total(items) == 4
@@ -40 +40 @@
-    with pytest.raises(OldError):
+    with pytest.raises(NewError):
@@ -50 +50 @@
-    assert keep_name(x) == 1
+    assert other_name(x) == 1
@@ -60,2 +59,0 @@
-    self.assertEqual(len(rows), 2)
-    x = setup()
@@ -70 +68 @@
-    # assert old comment
+    # assert new comment
@@ -80 +78 @@
-    assert x.count == 3
+    assert y.count == 3
diff --git a/web/src/app.test.ts b/web/src/app.test.ts
--- a/web/src/app.test.ts
+++ b/web/src/app.test.ts
@@ -4,2 +4,1 @@
-  it("should render the page", () => {
-  expect(render()).toBe(true);
+  it("should render the start page", () => {
diff --git a/web/src/other.test.ts b/web/src/other.test.ts
--- a/web/src/other.test.ts
+++ b/web/src/other.test.ts
@@ -1,0 +2 @@
+  expect(render()).toBe(true);
"""


def self_test() -> int:
    gone = {"OldError"}.__contains__
    c = Classifier(ASSERTION_PATTERNS, gone)
    found = {(f.file, f.line): f.kind for f in c.classify(parse_diff(SELF_TEST_DIFF))}
    expected = {
        ("tests/test_store.py", 10): "rename-only",   # qualifier dropped before a call
        ("tests/test_store.py", 20): "rename-only",   # a.b.f( -> c.f(
        ("tests/test_store.py", 30): "changed",       # expected value changed
        ("tests/test_store.py", 40): "rename-only",   # OldError no longer exists
        ("tests/test_store.py", 50): "changed",       # keep_name still exists -> real change
        ("tests/test_store.py", 60): "removed",
        ("tests/test_store.py", 80): "changed",       # attribute qualifier is not a symbol move
        ("web/src/app.test.ts", 5): "moved",           # test names are not assertions
    }
    errors = [f"{k}: expected {v}, got {found.get(k)}" for k, v in expected.items() if found.get(k) != v]
    errors += [f"{k}: unexpected finding {v}" for k, v in found.items() if k not in expected]

    globs = [glob_to_regex(g) for g in DEFAULT_GLOBS]
    for path, want in [("tests/a.py", True), ("svc/tests/unit/a.py", True), ("svc/test_x.py", True),
                       ("pkg/x_test.py", True), ("web/src/a.spec.tsx", True),
                       ("api/src/test/java/FooTest.java", True), ("Api.Tests/FooTests.cs", True),
                       ("svc/app.py", False), ("web/src/app.ts", False), ("docs/testing.md", False)]:
        if matches_any(path, globs) != want:
            errors.append(f"glob: {path} expected {want}")

    findings = c.classify(parse_diff(SELF_TEST_DIFF))
    apply_allow(findings, ["tests/test_store.py:30", "tests/test_store.py:50",
                           "tests/test_store.py:60", "tests/test_store.py:80"])
    if failing(findings):
        errors.append("allow: --allow did not clear the listed findings")

    if errors:
        print("self-test FAILED:\n  " + "\n  ".join(errors))
        return 1
    print(f"self-test OK ({len(expected)} diff cases, 10 glob cases, allow-list)")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0],
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--base", help="git base ref (default: merge-base of HEAD with the default branch)")
    ap.add_argument("--repo", default=".", help="repository root (default: .)")
    ap.add_argument("--glob", action="append", help="test-file glob, repeatable; replaces the defaults")
    ap.add_argument("--allow", action="append", metavar="FILE:LINE",
                    help="accept a changed / removed assertion at this base-side location, repeatable")
    ap.add_argument("--assert-pattern", action="append", metavar="REGEX",
                    help="extra regex that marks an assertion line, repeatable")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--verbose", action="store_true", help="also list rename-only and moved lines")
    ap.add_argument("--self-test", action="store_true", help="run the built-in tests and exit")
    args = ap.parse_args(argv)
    if args.self_test:
        return self_test()
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
