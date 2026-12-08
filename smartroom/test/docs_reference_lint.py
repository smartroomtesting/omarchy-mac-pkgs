#!/usr/bin/env python3
"""Fail when markdown points at code by line number, or names a file, path or
route that is not in this repository.

Every tracked *.md file is read. Fenced code blocks are not read for paths and
links (they hold commands and sample output) but are read for line references
and routes.

1. Line references are rejected. They go stale at the next edit; name the
   function, constant or call instead.
   - `file.ext:123`, `file.ext:12-30`, `file.ext:12,40`
   - a code span that is only a line list: `:586-631`, `:82-84, :191-265`
   - `#L45` and `#L10-L20` anchors, in links or prose
   - `name` (50-63) or `name` (54, 68, 307-313): a range or list of lines
     after a code span
   - `file.ext`, line 45
2. A path the doc names must exist. A code span or link target is a claim when
   it is a relative path whose first segment is a top-level entry of this
   repository, a `./` or `../` path, or a bare markdown file name. It must be
   a tracked file or directory, relative to the repo root or to the doc, a
   bare name that some tracked file carries, a path relative to a package
   directory (a suffix of a tracked path), or a `/.../` shorthand for some
   directories in between. A path that git ignores is a
   build or runtime output, not a repo file, and passes. Other bare names
   (`install.sh`) are not checked: with no directory they may be a script on
   the host, inside an image, or in another repository.
3. When docs-reference-allow.txt has `routes` entries, an `/api/...`, `/ws/...`
   or `/ops...` route a doc names must be defined in those source files: every
   fixed segment appears, in order, on one line (a regex or string literal).
   A `:id`, `<id>` or `{id}` segment matches anything.

docs-reference-allow.txt, one entry per line, tab separated:
    ref <TAB> regex <TAB> reason [<TAB> doc-regex]
        a path or route the docs may name though it is not in this checkout
        (a branch name, another repository's file, a runtime file);
        doc-regex limits it to the docs whose path matches
    lineref <TAB> regex <TAB> reason
        a line that is not a source line reference, such as an HTTP status
        list; the regex is searched in the line
    routes <TAB> regex <TAB> reason
        repo files (not matching \\.test\\.) whose lines define routes
An entry that matches nothing fails, so the list cannot outlive what it excuses.
Standard library only.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ALLOW_FILE = "docs-reference-allow.txt"
LINE_EXTS = ("sh", "py", "js", "mjs", "cjs", "ts", "swift", "md", "yml", "yaml", "html", "css", "c", "h", "m", "tsx", "bash", "mm", "cc", "cpp", "json", "conf", "service", "timer", "toml", "txt", "plist")

FENCE = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
SPAN = re.compile(r"(?<!`)(`+)(?!`)(.+?)(?<!`)\1(?!`)")
LINK = re.compile(r"!?\[[^\]\n]*\]\(\s*(<[^>\n]*>|[^)\s]+)(?:\s+\"[^\"]*\")?\s*\)")
LINK_DEF = re.compile(r"^\s{0,3}\[[^\]\n]+\]:\s*(<[^>\n]*>|\S+)")

EXT_ALT = "|".join(LINE_EXTS)
FILE_LINE = re.compile(
    r"(?<![\w/.:-])((?:[A-Za-z0-9_.+-]+/)*[A-Za-z_][A-Za-z0-9_+-]*\.(?:" + EXT_ALT + r")):(\d+(?:\s*[-\u2013,]\s*\d+)*)"
)
SPAN_LINES = re.compile(r"^:\d+(?:\s*[-\u2013,]\s*:?\d+)*$")
ANCHOR = re.compile(r"(?<!&)#L\d+(?:-L?\d+)?\b")
PAREN_LINES = re.compile(
    r"`[^`\n]+`\s*\((?:lines?\s+)?(?:\d{1,5}\s*[-\u2013]\s*\d{1,5}(?:\s*,\s*\d{1,5}(?:\s*[-\u2013]\s*\d{1,5})?)*"
    r"|\d{1,5}(?:\s*[-\u2013]\s*\d{1,5})?(?:\s*,\s*\d{1,5}(?:\s*[-\u2013]\s*\d{1,5})?)+)\)"
)
SPAN_THEN_LINE = re.compile(r"`[^`\n]*\.(?:" + EXT_ALT + r")`\s*[,(]?\s*(?:lines?|ll?\.)\s*\d+")

PATH_TOKEN = re.compile(r"^(?:\.{1,2}/)*[A-Za-z0-9_.][A-Za-z0-9_.+,\-]*(?:/[A-Za-z0-9_.+,\-]+)*/?$")
BAD_TOKEN_CHARS = set("*?<>{}$=|()[]\\\"'@~\u2026!&;:#%^")
ROUTE = re.compile(r"(?<![A-Za-z0-9_.\-/])(/(?:api|ws|ops)(?:/[A-Za-z0-9_:<>{}.\-]+)*)")
PARAM_SEG = re.compile(r"^(?::\w+|<[^>]*>|\{[^}]*\}|\.\.\.|\*)$")


def git_files(root: Path) -> list[str]:
    out = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], capture_output=True, check=True).stdout
    return [n.decode("utf-8", "surrogateescape") for n in out.split(b"\0") if n]


class Allow:
    def __init__(self, path: Path):
        self.path = path
        self.refs: list[list] = []
        self.linerefs: list[list] = []
        self.routes: list[re.Pattern] = []
        if not path.is_file():
            return
        for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            if not raw.strip() or raw.startswith("#"):
                continue
            parts = raw.split("\t")
            if len(parts) < 3 or not parts[2].strip():
                raise SystemExit(f"{path.name}:{number}: need kind, regex, and a reason")
            kind, pattern = parts[0], parts[1]
            try:
                compiled = re.compile(pattern)
                scope = re.compile(parts[3]) if len(parts) > 3 and parts[3] else None
            except re.error as exc:
                raise SystemExit(f"{path.name}:{number}: {exc}") from exc
            if kind == "ref":
                self.refs.append([number, compiled, scope, 0, pattern])
            elif kind == "lineref":
                self.linerefs.append([number, compiled, None, 0, pattern])
            elif kind == "routes":
                self.routes.append(compiled)
            else:
                raise SystemExit(f"{path.name}:{number}: unknown kind {kind}")

    def allows_ref(self, doc: str, ref: str) -> bool:
        hit = False
        for entry in self.refs:
            if entry[1].search(ref) and (entry[2] is None or entry[2].search(doc)):
                entry[3] += 1
                hit = True
        return hit

    def allows_line(self, line: str) -> bool:
        hit = False
        for entry in self.linerefs:
            if entry[1].search(line):
                entry[3] += 1
                hit = True
        return hit

    def unused(self) -> list[str]:
        out = []
        for entry in self.refs + self.linerefs:
            if entry[3] == 0:
                out.append(f"{self.path.name}:{entry[0]}: unused entry {entry[4]!r}: remove it")
        return out


class Repo:
    def __init__(self, root: Path):
        self.root = root
        self.files = git_files(root)
        self.tracked = set(self.files)
        self.dirs: set[str] = set()
        for name in self.files:
            d = os.path.dirname(name)
            while d:
                self.dirs.add(d)
                d = os.path.dirname(d)
        self.top = {name.split("/")[0] for name in self.files}
        self.basenames = {os.path.basename(name) for name in self.files}
        self.suffixes: set[str] = set()
        for name in list(self.tracked) + list(self.dirs):
            parts = name.split("/")
            for i in range(1, len(parts)):
                self.suffixes.add("/".join(parts[i:]))
        self._ignored: dict[str, bool] = {}

    def exists(self, rel: str) -> bool:
        rel = os.path.normpath(rel)
        return rel in self.tracked or rel in self.dirs

    def ignored(self, rel: str) -> bool:
        rel = os.path.normpath(rel)
        if rel not in self._ignored:
            hit = False
            # A directory-only pattern (`test-runs/`) matches only with the slash.
            for cand in (rel, rel + "/"):
                run = subprocess.run(
                    ["git", "-C", str(self.root), "check-ignore", "-q", "--no-index", "--", cand],
                    capture_output=True,
                )
                if run.returncode == 0:
                    hit = True
                    break
            self._ignored[rel] = hit
        return self._ignored[rel]

    def resolves(self, doc: str, token: str) -> bool:
        """token is a repo path as written in doc."""
        base = os.path.dirname(doc)
        cands = [token]
        if base:
            cands.append(os.path.join(base, token))
        if token.startswith("/"):
            cands = [token.lstrip("/")]
        if any(self.exists(c) or self.ignored(c) for c in cands):
            return True
        if "/.../" in token:
            # `omarchy-mac-boot/.../omarchy-mac-first-boot`: some directory in between.
            head, tail = token.split("/.../", 1)
            return any(
                n.startswith(head + "/") and n.endswith("/" + tail) for n in list(self.tracked) + list(self.dirs)
            )
        # A path written from a package directory: `Sources/X.swift` under `Recovery/`.
        t = os.path.normpath(token)
        return "/" in t and t in self.suffixes


def doc_lines(text: str):
    fence = None
    for number, line in enumerate(text.split("\n"), 1):
        match = FENCE.match(line)
        if match:
            marker = match.group(1)
            if fence is None:
                fence = marker[0]
                yield number, line, True
                continue
            if marker[0] == fence:
                fence = None
                yield number, line, True
                continue
        yield number, line, fence is not None


def span_tokens(span: str):
    text = span.strip()
    for token in text.split():
        token = token.strip(",;.)")
        token = token.lstrip("(")
        if token:
            yield token


def claim_of(repo: Repo, doc: str, token: str):
    """Return the path a token claims, or None when it does not name a repo file."""
    if not token or token[0] in "/-~$#%" or "://" in token:
        return None
    if any(ch in BAD_TOKEN_CHARS for ch in token):
        return None
    if not PATH_TOKEN.match(token):
        return None
    stripped = token
    while stripped.startswith("./"):
        stripped = stripped[2:]
    rel_to_doc = stripped.startswith("../")
    if "/" in stripped:
        first = stripped.split("/")[0]
        if rel_to_doc or first in repo.top or token.startswith("./"):
            return token.rstrip("/")
        return None
    if stripped.endswith(".md") and not stripped.startswith("."):
        return stripped
    return None


def claim_exists(repo: Repo, doc: str, claim: str) -> bool:
    token = claim
    base = os.path.dirname(doc)
    if token.startswith("../"):
        if repo.exists(os.path.join(base, token)) or repo.ignored(os.path.normpath(os.path.join(base, token))):
            return True
        # `../` inside a fence can be written from any directory of the repo.
        while token.startswith("../"):
            token = token[3:]
        return "/" in token and token in repo.suffixes
    while token.startswith("./"):
        token = token[2:]
    if "/" in token:
        return repo.resolves(doc, token)
    if token in repo.basenames:
        return True
    return repo.resolves(doc, token)


def whole_exists(repo: Repo, doc: str, text: str) -> bool:
    """A code span with spaces, such as `Development/Run Simulation.command`."""
    if not re.match(r"^[A-Za-z0-9_.][A-Za-z0-9_.+ /,-]*$", text) or "/" not in text:
        return False
    first = text.split("/")[0]
    while first.startswith("./"):
        first = first[2:]
    if first not in repo.top and not text.startswith("."):
        return False
    return repo.resolves(doc, text) or repo.exists(os.path.join(os.path.dirname(doc), text))


def route_lines(repo: Repo, allow: Allow) -> list[str]:
    lines: list[str] = []
    for name in repo.files:
        if re.search(r"\.test\.", name):
            continue
        if not any(rule.search(name) for rule in allow.routes):
            continue
        try:
            text = (repo.root / name).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        lines.extend(line.replace("\\/", "/") for line in text.split("\n"))
    return lines


def route_defined(route: str, lines: list[str]) -> bool:
    path = route.split("?")[0].rstrip("/") or "/"
    segs = [s for s in path.strip("/").split("/") if s and not PARAM_SEG.match(s)]
    if not segs:
        return True
    patterns = [re.compile(r"(?<![\w-])" + re.escape(seg) + r"(?![\w-])") for seg in segs]
    for line in lines:
        pos = 0
        for pattern in patterns:
            found = pattern.search(line, pos)
            if not found:
                break
            pos = found.end()
        else:
            return True
    return False


def check(root: Path) -> list[str]:
    repo = Repo(root)
    allow = Allow(root / ALLOW_FILE)
    problems: list[str] = []
    routes = route_lines(repo, allow) if allow.routes else None
    seen: set[tuple] = set()

    def add(key, message):
        if key not in seen:
            seen.add(key)
            problems.append(message)

    for doc in sorted(n for n in repo.files if n.endswith(".md")):
        path = root / doc
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="replace")
        for number, line, in_fence in doc_lines(text):
            where = f"{doc}:{number}"
            if not allow.allows_line(line):
                hits = []
                for m in FILE_LINE.finditer(line):
                    hits.append(f"line reference {m.group(0)}")
                for m in SPAN.finditer(line):
                    if SPAN_LINES.match(m.group(2).strip()):
                        hits.append(f"line reference `{m.group(2).strip()}`")
                for m in ANCHOR.finditer(line):
                    hits.append(f"line anchor {m.group(0)}")
                for m in PAREN_LINES.finditer(line):
                    hits.append(f"line numbers after a code span: {m.group(0)}")
                for m in SPAN_THEN_LINE.finditer(line):
                    hits.append(f"line number after a file: {m.group(0)}")
                for hit in hits:
                    add((where, hit), f"{where}: {hit}; name the function, constant or call instead")
            if routes is not None:
                for m in ROUTE.finditer(line):
                    route = m.group(1)
                    if allow.allows_ref(doc, route):
                        continue
                    if not route_defined(route, routes):
                        add((doc, route), f"{where}: names route {route}, which no route source defines")
            if in_fence:
                continue
            claims = []
            local_line = line
            for lm in LINK.finditer(line):
                if re.match(r"<?[A-Za-z][A-Za-z0-9+.-]*:", lm.group(1)):
                    # A link to another site: its label names that site's file.
                    local_line = local_line.replace(lm.group(0), " " * len(lm.group(0)), 1)
            for m in SPAN.finditer(local_line):
                whole = m.group(2).strip()
                if " " in whole and " " not in whole.strip("/").replace(" ", "") and whole_exists(repo, doc, whole):
                    continue
                for token in span_tokens(whole):
                    claim = claim_of(repo, doc, token)
                    if claim:
                        claims.append(claim)
            targets = [m.group(1) for m in LINK.finditer(line)]
            definition = LINK_DEF.match(line)
            if definition:
                targets.append(definition.group(1))
            for target in targets:
                target = target.strip("<>")
                if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("#") or "{{" in target:
                    continue
                target = target.split("#")[0].split("?")[0]
                if not target:
                    continue
                if target.startswith("/"):
                    target = target.lstrip("/")
                    if not (repo.exists(target) or repo.ignored(target)):
                        claims.append("/" + target)
                    continue
                if not (repo.exists(os.path.join(os.path.dirname(doc), target)) or repo.exists(target)):
                    claims.append(target if target.startswith(".") else "./" + target)
            for claim in claims:
                if not claim.startswith("/") and claim_exists(repo, doc, claim):
                    continue
                if allow.allows_ref(doc, claim):
                    continue
                add((doc, claim), f"{where}: names {claim}, which is not in this repository")
    problems.extend(allow.unused())
    return problems


def find_root() -> Path:
    here = Path(__file__).resolve()
    for candidate in here.parents:
        if (candidate / ALLOW_FILE).is_file() and (candidate / ".git").exists():
            return candidate
    raise SystemExit(f"{ALLOW_FILE} not found above the lint")


def self_test() -> None:
    def run(tree: dict[str, str], ignore: str = "") -> list[str]:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            files = dict(tree)
            files[".gitignore"] = ignore
            for name, body in files.items():
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(body, encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "-A"], check=True)
            return check(root)

    base = {
        "src/real.js": "x\n",
        "server/routes.js": "m(/^\\/api\\/ops\\/rooms\\/([^/]+)\\/amp-check$/)\n",
        "docs-reference-allow.txt": "routes\t^server/\tthe server\n",
    }

    def doc(body: str, extra: dict[str, str] | None = None, ignore: str = "") -> list[str]:
        tree = dict(base)
        tree["docs/a.md"] = body
        tree.update(extra or {})
        return run(tree, ignore)

    cases = [
        ("clean doc passes", "Run `src/real.js`, see [x](../src/real.js) and `POST /api/ops/rooms/:id/amp-check`.\n", [], True),
        ("file:line fails", "See `src/real.js:12`.\n", [], False),
        ("file:line range fails", "See src/real.js:12-30 here.\n", [], False),
        ("file:line list fails", "See `src/real.js:12,40`.\n", [], False),
        ("shorthand span fails", "See `src/real.js` `:586-631`.\n", [], False),
        ("anchor fails", "[x](https://example.org/blob/main/a.js#L45)\n", [], False),
        ("paren range fails", "The `run` (50-63) call.\n", [], False),
        ("paren list fails", "The `run` (54, 68, 307-313) call.\n", [], False),
        ("line word fails", "`src/real.js`, line 45.\n", [], False),
        ("a status code in parens passes", "It answers `ok` (202).\n", [], True),
        ("a host and port passes", "Listens on 127.0.0.1:3100 and `127.0.0.1:3100`.\n", [], True),
        ("missing path fails", "See `src/gone.js`.\n", [], False),
        ("missing nested path fails", "See `src/sub/gone.js`.\n", [], False),
        ("missing bare doc fails", "Read `gone.md`.\n", [], False),
        ("bare script is not checked", "Run `gone.sh`.\n", [], True),
        ("bare name found elsewhere passes", "Read `b.md`.\n", [("docs/sub/b.md", "b\n")], True),
        ("missing link target fails", "[x](gone.md)\n", [], False),
        ("link to a doc passes", "[x](b.md#top)\n", [("docs/b.md", "b\n")], True),
        ("templated link passes", "[x]({{page:b}})\n", [], True),
        ("unknown top-level dir is not a claim", "Reads `data/state.json`.\n", [], True),
        ("runtime file is not a claim", "Writes `state.json`.\n", [], True),
        ("fenced path is not read", "```\nsrc/gone.js\n```\n", [], True),
        ("fenced line ref still fails", "```\nsrc/real.js:12\n```\n", [], False),
        ("ignored path passes", "Builds `src/out.js`.\n", [], True),
        ("missing route fails", "`GET /api/ops/rooms/:id/gone`\n", [], False),
        ("missing route in a fence fails", "```\nGET /api/ops/gone\n```\n", [], False),
        ("route with other params passes", "`POST /api/ops/rooms/<id>/amp-check?x=1`\n", [], True),
    ]
    failures = 0
    for label, body, extra, want_ok in cases:
        extra_map = dict(extra)
        ignore = "src/out.js\n" if label == "ignored path passes" else ""
        got = doc(body, extra_map, ignore)
        if bool(got) == want_ok:
            print(f"not ok - {label}: {got}")
            failures += 1
        else:
            print(f"ok - {label}")
    allowed = dict(base)
    allowed["docs/a.md"] = "On branch `src/branch`.\n"
    allowed["docs-reference-allow.txt"] = base["docs-reference-allow.txt"] + "ref\t^src/branch$\ta git branch name\n"
    unused = dict(allowed)
    unused["docs/a.md"] = "Nothing named.\n"
    for label, tree, want_ok in (("allow entry passes", allowed, True), ("unused allow entry fails", unused, False)):
        got = run(tree)
        if bool(got) == want_ok:
            print(f"not ok - {label}: {got}")
            failures += 1
        else:
            print(f"ok - {label}")
    if failures:
        raise SystemExit(f"self-test: {failures} failed")
    print("self-test ok")


def main() -> int:
    if "--self-test" in sys.argv[1:]:
        self_test()
        return 0
    problems = check(find_root())
    if problems:
        print(f"{len(problems)} docs reference problem(s):", file=sys.stderr)
        for problem in problems[:300]:
            print(problem, file=sys.stderr)
        return 1
    print("docs references ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
