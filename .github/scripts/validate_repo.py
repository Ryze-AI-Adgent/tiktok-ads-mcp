#!/usr/bin/env python3
"""Checks a Ryze AI skill repository. Standard library only, Python 3.8+.

Run locally from the repository root:
    python .github/scripts/validate_repo.py .

Modes:
    (default)        errors fail (exit code 1); LIVE/CHECK markers are listed as warnings
    --public         LIVE/CHECK markers become errors (same as env RYZE_PUBLIC=true)
    --template       for the blueprint itself: every {{...}} is a warning, {{REPO_NAME}} is accepted
                     as utm_campaign, HTML comments in skills/ are warnings
    --base <ref>     pull request mode: if skills/ changed since <ref>, the version in
                     .claude-plugin/plugin.json must differ from <ref> and CHANGELOG.md must change
    --check-links    only open every external link (timeout, retries); exit 1 if any is broken.
                     Skips tests/*/evals/ (regexes, invented probe links), text inside LIVE/CHECK markers
                     and links starting with any --skip-prefix
    --summary <file> also append a Markdown summary (markers, warnings, errors) to <file>

The repository name (utm_campaign) is --repo-name, else $GITHUB_REPOSITORY, else the name of the git
remote 'origin' (when the folder is the clone root), else the folder name.
Skipped while walking: .git/, node_modules/, .github/fixtures/ (bad examples, checked by their own CI job);
with --template also org-profile/ and optional-mcp-repo-only/ (blueprint-only folders).
Links to get-ryze.ai are not checked inside HTML comments, nor inside code (fenced blocks, `inline`) outside
skills/ (BLUEPRINT 2.2: code blocks are not labelled). HTML comments: error in skills/, and in README.md
with --public (warning otherwise). Relative links to a folder in .md files are errors (GitHub makes them
/tree/): [text](x/), reference definitions "[label]: x/" and HTML href="x/" / src="x/" alike.
Hidden characters are errors also when written as escapes that a parser decodes: "\\u202e" in a JSON string,
in a double-quoted YAML string of SKILL.md front matter or of any .yml/.yaml file.
Links in skills/<s>/SKILL.md, skills/<s>/references/*.md and tests/<s>/expected.md must be in
skills/<s>/references/links.md or be a get-ryze.ai link of skills/<s>/SKILL.md; links in examples/**/*.md
may come from any skill's list (compared without utm_* parameters).
One utm_content in two files is an error; links.md, examples/ and tests/ are not counted (they repeat the
skill's own links or mention places as text).
Every error has a code in square brackets, e.g. [utm-missing]; the bad-fixtures job matches on it.
Pages people read first (README.md, connector/README.md, examples/**/*.md) must show no LIVE/CHECK markers in any
mode ([marker-visible]); open publishing work lives in PUBLISHING-CHECKLIST.md as "- [ ] ..." lines. Each open line
is a marker: listed while the repository is private, an error with --public. Ticked lines "- [x]" are done.
"""

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from urllib.parse import parse_qsl, unquote, urlencode, urlsplit, urlunsplit

SELF_REL = ".github/scripts/validate_repo.py"
SKIP_DIRS = {".git", "node_modules"}
SKIP_REL_DIRS = {".github/fixtures"}
TEMPLATE_SKIP_DIRS = {"org-profile", "optional-mcp-repo-only"}  # blueprint-only folders, not copied into a skill repo
TEXT_EXT = {
    ".md", ".markdown", ".json", ".yml", ".yaml", ".txt", ".csv", ".tsv", ".py", ".sh", ".bash",
    ".js", ".mjs", ".cjs", ".ts", ".toml", ".html", ".htm", ".xml", ".svg", ".cfg", ".ini", "",
}
UTM_MEDIUMS = {"readme", "skill", "plugin", "issue", "about", "org-profile", "registry", "release"}
REPO_PLACEHOLDER = "{{REPO_NAME}}"
NO_UTM_PREFIXES = ("https://connector.get-ryze.ai/mcp",)  # the MCP server address carries no labels
NO_UTM_RE = re.compile(r"^(?:https?://)?connector\.get-ryze\.ai/mcp\b", re.I)
# Internal traces that must not reach a public repository; checked in every text file except this script.
# In an SEO repository that really uses the paid DataForSEO call, pass --allow-dataforseo.
TRACE_RE = re.compile(r"[A-Za-z]:\\(?:ClaudeProjects|Users)|D:\\|reviews\\|<!-- more-repos -->|marketplace rule|"
                      r"native__dataforseo|Ryze-Workspace|ClaudeProjects|Account2|(?<![\w./-])sources/|ГЛАВНОЕ")

# Hidden content. Characters are written as escapes so this file never contains them.
# U+E0000-E007F are Unicode tag characters ("ASCII smuggling"): invisible text an agent still reads.
INVISIBLE = (set(range(0x200B, 0x2010)) | set(range(0x2060, 0x2065)) | {0xFEFF, 0x00AD, 0x180E, 0x2028, 0x2029}
             | set(range(0xE0000, 0xE0080)))
BIDI = set(range(0x202A, 0x202F)) | set(range(0x2066, 0x206A))
PIPE_TO_SHELL_RE = re.compile(r"\b(?:curl|wget)\b[^\n]*\|\s*(?:sudo(?:\s+-\S+)*\s+)?(?:ba|z|da|k)?sh\b"
                              r"|\b(?:ba|z|da|k)?sh\s+<\(\s*(?:curl|wget)\b"
                              r"|\b(?:ba|z|da|k)?sh\s+-c\s+[\"']?\$\(\s*(?:curl|wget)\b")

PLACEHOLDER_RE = re.compile(r"(?<!\$)\{\{(.*?)\}\}", re.S)
CHECKLIST_REL = ".github/PUBLISHING-CHECKLIST.md"
CHECKLIST_OPEN_RE = re.compile(r"^\s*[-*+]\s+\[ \]\s+(.+?)\s*$")
DOC_MENTIONS = {"LIVE:", "CHECK:"}  # empty markers name the convention in docs: "`{{LIVE:}}` marks ..."
URL_RE = re.compile(r"https?://[^\s<>()\[\]\"'`|\\]+")
RYZE_RE = re.compile(r"(?<![A-Za-z0-9@/.\-])((?:https?://)?(?:[a-z0-9-]+\.)*get-ryze\.ai[^\s)\]\"'<>`|\\]*)", re.I)
RYZE_SCHEMELESS_RE = re.compile(r"(?<=[\"'(=\s])//(?:[a-z0-9-]+\.)*get-ryze\.ai\b[^\s)\]\"'<>`|\\]*", re.I)
# Relative links in Markdown: inline [text](target), reference definitions "[label]: target" (not footnotes
# "[^1]: ...") and HTML attributes href=/src= (GitHub turns all of them into /tree/ addresses for a folder).
LOCAL_LINK_RES = (
    re.compile(r"\]\(\s*([^)\s]+)"),
    re.compile(r"^(?:[ \t]*(?:>[ \t]?|[-*+][ \t]+|\d{1,9}[.)][ \t]+))*[ \t]{0,3}\[(?!\^)(?:[^\]\\]|\\.)+\]:[ \t]*"
               r"(<[^>\n]*>|\S+)(?:[ \t]+(?:\"[^\"]*\"|'[^']*'|\([^)]*\)))?[ \t]*$"),
    re.compile(r"<[A-Za-z][^>]*?\s(?:href|src)\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|([^\s\"'=<>`]+))", re.I),
)
DQ_STRING_RE = re.compile(r'"((?:[^"\\\n]|\\.)*)"')
RYZE_HOST_RE = re.compile(r"(?:^|\.)get-ryze\.ai$", re.I)
TREE_RE = re.compile(r"github\.com/[A-Za-z0-9_.\-]+/[A-Za-z0-9_.\-]+/tree/")
NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DONT_USE_RE = re.compile(r"\b(?:don['\u2019]t|do not) use\b", re.I)


class Report:
    def __init__(self, public, template):
        self.public = public
        self.template = template
        self.errors, self.warnings, self.markers = [], [], []
        self.gha = os.environ.get("GITHUB_ACTIONS") == "true"

    def _emit(self, kind, code, where, msg):
        line = f"{kind} [{code}] {where}: {msg}" if where else f"{kind} [{code}] {msg}"
        print(line)
        if self.gha and kind in ("ERROR", "WARN"):
            f, _, ln = (where or "").partition(":")
            level = "error" if kind == "ERROR" else "warning"
            loc = f" file={f}" + (f",line={ln}" if ln.isdigit() else "") if f else ""
            print(f"::{level}{loc}::[{code}] {msg}")
        return line

    def error(self, code, where, msg):
        self.errors.append(self._emit("ERROR", code, where, msg))

    def warn(self, code, where, msg):
        self.warnings.append(self._emit("WARN", code, where, msg))

    def soft(self, code, where, msg):
        """Error normally, warning in --template mode."""
        (self.warn if self.template else self.error)(code, where, msg)

    def marker(self, where, text):
        self.markers.append(f"{where}: {text}")
        if self.public:
            self.error("marker-public", where, f"{text} must be resolved before going public")
        else:
            self._emit("MARK", "marker", where, text)


def rel(root, path):
    return os.path.relpath(path, root).replace(os.sep, "/")


def walk(root, template=False):
    skip_rel = SKIP_REL_DIRS | (TEMPLATE_SKIP_DIRS if template else set())
    for dirpath, dirs, files in os.walk(root):
        r = rel(root, dirpath)
        r = "" if r == "." else r + "/"
        dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS and (r + d) not in skip_rel)
        for f in sorted(files):
            yield r + f


def read_text(root, relpath):
    """Text content, or None for binary / non-text files."""
    if os.path.splitext(relpath)[1].lower() not in TEXT_EXT:
        return None
    try:
        with open(os.path.join(root, relpath), "rb") as fh:
            data = fh.read()
    except OSError:
        return None
    if b"\0" in data:
        return None
    return data.decode("utf-8", errors="replace")


def load_json(root, relpath, rep):
    p = os.path.join(root, relpath)
    if not os.path.isfile(p):
        return None
    try:
        with open(p, encoding="utf-8-sig") as fh:
            return json.load(fh)
    except (ValueError, OSError) as e:
        rep.error("json-invalid", relpath, f"not valid JSON ({e})")
        return False


def strip_url(u):
    u = u.replace("&amp;", "&")
    while u and u[-1] in ".,;:!?*_'\"":
        u = u[:-1]
    return u


def norm_url(u):
    """Address without utm_* parameters and fragment, for allow-list comparison."""
    s = urlsplit(strip_url(u))
    q = [(k, v) for k, v in parse_qsl(s.query, keep_blank_values=True) if not k.lower().startswith("utm_")]
    path = s.path.rstrip("/")
    return urlunsplit((s.scheme.lower(), s.netloc.lower(), path, urlencode(sorted(q)), ""))


# ---------- front matter (small YAML subset, no PyYAML) ----------

YAML_ESCAPES = {"0": "\0", "a": "\a", "b": "\b", "t": "\t", "\t": "\t", "n": "\n", "v": "\v", "f": "\f",
                "r": "\r", "e": "\x1b", " ": " ", '"': '"', "/": "/", "\\": "\\", "N": "\x85", "_": "\xa0",
                "L": "\u2028", "P": "\u2029"}
YAML_ESCAPE_RE = re.compile(r"\\(u[dD][89abAB][0-9a-fA-F]{2}\\u[dD][c-fC-F][0-9a-fA-F]{2}"
                            r"|x[0-9A-Fa-f]{2}|u[0-9A-Fa-f]{4}|U[0-9A-Fa-f]{8}|.)", re.S)


def escape_cp(e):
    """Code point of a hex escape body ('u202e', 'x41', 'ud83d\\ude00' surrogate pair), else None."""
    if len(e) == 11:
        hi, lo = int(e[1:5], 16), int(e[7:11], 16)
        return 0x10000 + ((hi - 0xD800) << 10) + (lo - 0xDC00)
    if e[0] in "xuU" and len(e) > 1:
        return int(e[1:], 16)
    return None


def hidden_name(cp):
    return "invisible" if cp in INVISIBLE else "text direction" if cp in BIDI else None


def yaml_unescape(body, where, rep):
    """Decodes a double-quoted YAML string the way a YAML parser does. Escaped hidden characters
    (e.g. "\\u202e") are plain letters in the file and only appear here, so they are reported here."""
    def sub(m):
        e = m.group(1)
        cp = escape_cp(e)
        if cp is not None:
            if cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
                rep.error("frontmatter-yaml", where, f"invalid escape '\\{e}' in a double-quoted string")
                return ""
            ch = chr(cp)
        elif e in YAML_ESCAPES:
            ch = YAML_ESCAPES[e]
        else:
            rep.error("frontmatter-yaml", where, f"unknown escape '\\{e}' in a double-quoted string")
            return e
        kind = hidden_name(ord(ch))
        if kind:
            rep.error("hidden-char", where, f"escaped {kind} character U+{ord(ch):04X} ('\\{e}') in a double-quoted YAML string")
        return ch
    return YAML_ESCAPE_RE.sub(sub, body)


def _scalar(raw, where, rep):
    v = raw.strip()
    if not v:
        return ""
    if v[0] in "\"'":
        q = v[0]
        end = v.rfind(q)
        if end == 0:
            rep.error("frontmatter-yaml", where, "unclosed quote")
            return v[1:]
        rest = v[end + 1:].strip()
        if rest and not rest.startswith("#"):
            rep.error("frontmatter-yaml", where, "text after a closing quote")
        body = v[1:end]
        if q == "'":
            return body.replace("''", "'")
        return yaml_unescape(body, where, rep)
    if rep.template and "{{" in v:
        return v  # template text: placeholders are filled before YAML matters
    if v[0] in "[{&*!%@`":
        rep.error("frontmatter-yaml", where, f"value starts with '{v[0]}': quote it")
    v = re.split(r"\s+#", v, maxsplit=1)[0].rstrip()
    if re.search(r":\s", v) or v.endswith(":"):
        rep.error("frontmatter-yaml", where, "unquoted value contains ': ' (invalid YAML); quote the value")
    return v


def parse_front_matter(text, relpath, rep):
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        rep.error("frontmatter-missing", relpath, "no front matter (file must start with ---)")
        return None
    try:
        end = next(i for i in range(1, len(lines)) if lines[i].strip() == "---")
    except StopIteration:
        rep.error("frontmatter-missing", relpath, "front matter is not closed with ---")
        return None
    fm, i = {}, 1
    while i < end:
        line = lines[i].rstrip("\r")
        where = f"{relpath}:{i + 1}"
        if not line.strip() or line.lstrip().startswith("#"):
            i += 1
            continue
        if line[0] in " \t":
            rep.error("frontmatter-yaml", where, "unexpected indentation")
            i += 1
            continue
        m = re.match(r"^([A-Za-z0-9_-]+):(?:\s(.*))?$", line) or re.match(r"^([A-Za-z0-9_-]+):$", line)
        if not m:
            rep.error("frontmatter-yaml", where, "expected 'key: value'")
            i += 1
            continue
        key, raw = m.group(1), (m.group(2) if m.lastindex and m.lastindex >= 2 else "") or ""
        if key in fm:
            rep.error("frontmatter-yaml", where, f"duplicate key '{key}'")
        i += 1
        block = []
        while i < end and (not lines[i].strip() or lines[i][0] in " \t"):
            block.append(lines[i].rstrip("\r"))
            i += 1
        while block and not block[-1].strip():
            block.pop()
        r = raw.strip()
        if r[:1] in ("|", ">"):
            parts = [b.strip() for b in block]
            fm[key] = ("\n" if r[0] == "|" else " ").join(parts).strip()
        elif not r and block:
            if all(re.match(r"^\s+[A-Za-z0-9_-]+:(\s|$)", b) or not b.strip() for b in block):
                fm[key] = {b.split(":", 1)[0].strip(): _scalar(b.split(":", 1)[1], where, rep)
                           for b in block if b.strip()}
            elif all(re.match(r"^\s+-\s", b) or not b.strip() for b in block):
                fm[key] = [_scalar(b.strip()[1:], where, rep) for b in block if b.strip()]
            else:
                fm[key] = _scalar(" ".join(b.strip() for b in block), where, rep)
        else:
            fm[key] = _scalar(" ".join([r] + [b.strip() for b in block]), where, rep)
    return fm


# ---------- checks ----------

def check_structure(root, rep, files):
    if "README.md" not in files:
        rep.soft("readme-missing", "", "README.md is missing")
    for f in ("LICENSE", ".github/CHANGELOG.md"):
        if f not in files:
            rep.warn("file-missing", "", f"{f} is missing")
    skills = sorted(f for f in files if re.fullmatch(r"skills/[^/]+/SKILL\.md", f))
    if not skills:
        rep.soft("nothing-checked", "", "no skills/*/SKILL.md found: a check that checks nothing fails")
    for m in (".claude-plugin/plugin.json", ".claude-plugin/marketplace.json"):
        if m not in files:
            rep.error("nothing-checked", "", f"{m} is missing: a check that checks nothing fails")
    if skills or ".claude-plugin/plugin.json" in files:
        # Gemini CLI is one of the supported agents (decision 21); every skill needs its link allow-list (K5).
        if "gemini-extension.json" not in files:
            rep.error("file-missing", "", "gemini-extension.json is missing")
        for f in sorted(set(f.split("/")[1] for f in files if re.match(r"skills/[^/]+/", f))):
            if f"skills/{f}/references/links.md" not in files:
                rep.error("file-missing", "", f"skills/{f}/references/links.md (allowed links) is missing")
            if f"tests/{f}/evals/ryze-mention.json" not in files:
                rep.warn("file-missing", "", f"tests/{f}/evals/ryze-mention.json is missing")
    return skills


def json_strings(d):
    if isinstance(d, str):
        yield d
    elif isinstance(d, dict):
        for k, v in d.items():
            yield k
            yield from json_strings(v)
    elif isinstance(d, list):
        for v in d:
            yield from json_strings(v)


def check_json_files(root, rep, files):
    data = {}
    for f in files:
        if f.endswith(".json"):
            d = load_json(root, f, rep)
            if d is not False:
                data[f] = d
                raw = read_text(root, f) or ""
                # escaped characters (e.g. "\u202e") are plain letters in the file and only appear after parsing
                bad = sorted({ord(c) for t in json_strings(d) for c in t
                              if (ord(c) in INVISIBLE or ord(c) in BIDI) and c not in raw})
                for cp in bad:
                    rep.error("hidden-char", f, f"escaped hidden character U+{cp:04X} in a JSON string")
    return data


def check_plugin_name(rep, where, name):
    if isinstance(name, str) and name.lower().startswith(("claude-", "anthropic-")):
        rep.error("plugin-name", where, f"plugin name '{name}' must not start with 'claude-' or 'anthropic-'")


def check_manifests(root, rep, data):
    plugin = data.get(".claude-plugin/plugin.json")
    market = data.get(".claude-plugin/marketplace.json")
    gemini = data.get("gemini-extension.json")
    version = plugin.get("version") if isinstance(plugin, dict) else None
    for f, d in ((".claude-plugin/plugin.json", plugin), ("connector/.claude-plugin/plugin.json",
                 data.get("connector/.claude-plugin/plugin.json"))):
        check_plugin_name(rep, f, d.get("name") if isinstance(d, dict) else None)
    if isinstance(plugin, dict):
        if not plugin.get("name"):
            rep.error("manifest", ".claude-plugin/plugin.json", "no name")
        if not version:
            rep.error("version", ".claude-plugin/plugin.json", "no version")
    if isinstance(market, dict):
        plugins = market.get("plugins")
        if not isinstance(plugins, list) or not plugins:
            rep.error("manifest", ".claude-plugin/marketplace.json", "no plugins list")
            plugins = []
        for p in plugins:
            if not isinstance(p, dict):
                continue
            src, name = p.get("source"), p.get("name")
            check_plugin_name(rep, ".claude-plugin/marketplace.json", name)
            if not isinstance(src, str):
                rep.warn("manifest", ".claude-plugin/marketplace.json", f"source of '{name}' is not a local path (check by hand)")
                continue
            f = os.path.normpath(os.path.join(src, ".claude-plugin", "plugin.json")).replace(os.sep, "/")
            pj = data.get(f)
            if pj is None:
                rep.error("manifest", ".claude-plugin/marketplace.json", f"plugin '{name}': {f} is missing")
                continue
            if isinstance(pj, dict) and pj.get("name") != name:
                rep.error("manifest", ".claude-plugin/marketplace.json", f"plugin name '{name}' differs from {f} ('{pj.get('name')}')")
            if "version" in p and isinstance(pj, dict) and p["version"] != pj.get("version"):
                rep.error("version-mismatch", ".claude-plugin/marketplace.json",
                          f"version of '{name}' is {p['version']}, {f} says {pj.get('version')}")
    if version and isinstance(gemini, dict):
        if gemini.get("version") != version:
            rep.error("version-mismatch", "gemini-extension.json",
                      f"version {gemini.get('version')} differs from .claude-plugin/plugin.json {version}")
    conn = data.get("connector/.claude-plugin/plugin.json")
    if isinstance(conn, dict):
        if version and conn.get("version") != version:
            rep.error("version-mismatch", "connector/.claude-plugin/plugin.json",
                      f"version {conn.get('version')} differs from .claude-plugin/plugin.json {version}")


def check_skills(root, rep, skills, version=None):
    for f in skills:
        folder = f.split("/")[1]
        text = read_text(root, f) or ""
        fm = parse_front_matter(text, f, rep)
        if fm is None:
            continue
        name = fm.get("name")
        if not isinstance(name, str) or not name:
            rep.error("name", f, "no name in front matter")
        elif "{{" in name:
            rep.soft("placeholder", f, f"name is a placeholder: {name}")
        else:
            if name != folder:
                rep.error("name-mismatch", f, f"name '{name}' differs from folder '{folder}'")
            if len(name) > 64:
                rep.error("name", f, f"name is {len(name)} characters, max 64")
            if not NAME_RE.match(name):
                rep.error("name", f, f"name '{name}' must be lowercase letters, digits and single hyphens")
        desc = fm.get("description")
        if not isinstance(desc, str) or not desc.strip():
            rep.error("description", f, "no description in front matter")
        else:
            n = len(desc)
            if n > 1024:
                rep.error("description-long", f, f"description is {n} characters, max 1024")
            elif n > 500:
                rep.warn("description-long", f, f"description is {n} characters (over 500; keep it short)")
            if not DONT_USE_RE.search(desc):
                rep.warn("description-dont-use", f, "description has no \"Don't use ...\" / \"Do not use ...\" sentence")
        meta = fm.get("metadata")
        mv = meta.get("version") if isinstance(meta, dict) else None
        if version and mv and "{{" not in mv and mv != version:
            rep.error("version-mismatch", f, f"metadata.version {mv} differs from .claude-plugin/plugin.json {version}")
        comp = fm.get("compatibility")
        if comp is not None and len(str(comp)) > 500:
            rep.error("compatibility-long", f, f"compatibility is {len(str(comp))} characters, max 500")


def check_tests(root, rep, files, data):
    for f in files:
        if re.fullmatch(r"tests/[^/]+/evals/triggers\.json", f):
            d = data.get(f)
            if not isinstance(d, dict):
                if d is not None:
                    rep.error("triggers", f, "must be a JSON object")
                continue
            for k in ("should_trigger", "should_not_trigger"):
                if not isinstance(d.get(k), list) or not d.get(k):
                    rep.error("triggers", f, f"'{k}' list is missing or empty")
            h = d.get("holdout")
            # holdout: a non-empty list, or an object that holds its own lists (e.g. prompts) with at least one phrase
            if not ((isinstance(h, list) and h) or
                    (isinstance(h, dict) and any(isinstance(v, list) and v for v in h.values()))):
                rep.error("triggers", f, "'holdout' set is missing or empty (a list, or an object with a non-empty list)")
    for f in files:
        if re.fullmatch(r"skills/[^/]+/SKILL\.md", f):
            s = f.split("/")[1]
            if f"tests/{s}/evals/triggers.json" not in files:
                rep.warn("triggers", "", f"tests/{s}/evals/triggers.json is missing")


def check_ryze_link(u, where, rep, ctx):
    if NO_UTM_RE.match(u):
        return
    if not u.lower().startswith("https://"):
        rep.error("ryze-https", where, f"get-ryze.ai link must start with https:// and have a full host: {u}")
        return
    q = {}
    for k, v in parse_qsl(urlsplit(u).query, keep_blank_values=True):
        q.setdefault(k, v)
    if q.get("utm_source") != "github":
        rep.error("utm-missing", where, f"utm_source=github missing: {u}")
    med = q.get("utm_medium")
    if not med:
        rep.error("utm-missing", where, f"utm_medium missing: {u}")
    elif med not in UTM_MEDIUMS:
        rep.error("utm-medium", where, f"utm_medium '{med}' not in {sorted(UTM_MEDIUMS)}: {u}")
    camp = q.get("utm_campaign")
    if not camp:
        rep.error("utm-missing", where, f"utm_campaign missing: {u}")
    elif camp != ctx["repo"] and not (rep.template and camp == REPO_PLACEHOLDER):
        rep.error("utm-campaign", where, f"utm_campaign '{camp}' must be the repository name '{ctx['repo']}' (or pass --repo-name): {u}")
    content = q.get("utm_content")
    if not content:
        rep.error("utm-missing", where, f"utm_content missing: {u}")
    else:
        if "{{" in content:
            rep.soft("placeholder", where, f"utm_content is a placeholder: {u}")
        elif not re.fullmatch(r"[a-z0-9_]+", content):
            rep.warn("utm-content-format", where, f"utm_content '{content}' should be lowercase latin with underscores")
        f = where.split(":")[0]
        # The allow-list and the copies of skill output (examples, expected results) repeat the skill's own links.
        if not (f.endswith("/references/links.md") or f.startswith(("examples/", "tests/"))):
            ctx["contents"].setdefault(content, set()).add(f)


MARKUP_EXT = {".md", ".markdown", ".html", ".htm", ".svg", ".xml"}


def markup_masks(lines, markdown):
    """For each line: (code mask, comment mask) per character, plus whether a comment is left open at the end.
    Code = fenced blocks and `inline code` (Markdown only); '<!--' inside code does not open a comment."""
    out, fence, in_comment = [], None, False
    for line in lines:
        code = [False] * (len(line) + 1)
        com = [False] * (len(line) + 1)
        st = line.lstrip()
        if markdown and not in_comment:
            m = re.match(r"(`{3,}|~{3,})", st)
            if fence:
                code = [True] * (len(line) + 1)
                if m and m.group(1)[0] == fence[0] and len(m.group(1)) >= len(fence) and not st[len(m.group(1)):].strip():
                    fence = None
                out.append((code, com))
                continue
            if m:
                fence = m.group(1)
                out.append(([True] * (len(line) + 1), com))
                continue
            i = 0
            while True:
                j = line.find("`", i)
                if j < 0:
                    break
                k = j
                while k < len(line) and line[k] == "`":
                    k += 1
                tick = line[j:k]
                e = line.find(tick, k)
                if e < 0:
                    break
                for x in range(j, e + len(tick)):
                    code[x] = True
                i = e + len(tick)
        i = 0
        while i < len(line):
            if in_comment:
                j = line.find("-->", i)
                stop = len(line) if j < 0 else j + 3
                for x in range(i, stop):
                    com[x] = True
                if j < 0:
                    break
                in_comment, i = False, stop
            else:
                j = line.find("<!--", i)
                while j >= 0 and code[j]:
                    j = line.find("<!--", j + 4)
                if j < 0:
                    break
                in_comment, i = True, j
        out.append((code, com))
    return out, in_comment


def is_comment_start(line, code, com):
    return any(com[j] and not code[j] and line.startswith("<!--", j) for j in range(len(line)))


def check_text_files(root, rep, files, ctx, allow_dataforseo):
    for f in files:
        text = read_text(root, f)
        if text is None:
            continue
        is_self = f == SELF_REL
        lines = text.split("\n")
        in_skills = f.startswith("skills/")
        ext = os.path.splitext(f)[1].lower()
        markup = ext in MARKUP_EXT
        if markup:
            masks, left_open = markup_masks(lines, ext in (".md", ".markdown"))
        else:
            masks, left_open = [([False] * (len(l) + 1), [False] * (len(l) + 1)) for l in lines], False
        for n, line in enumerate(lines, 1):
            where = f"{f}:{n}"
            # hidden characters (checked in this file too)
            for col, ch in enumerate(line, 1):
                cp = ord(ch)
                if cp == 0xFEFF and n == 1 and col == 1:
                    continue
                if cp in INVISIBLE:
                    rep.error("hidden-char", where, f"invisible character U+{cp:04X} at column {col}")
                elif cp in BIDI:
                    rep.error("hidden-char", where, f"text direction character U+{cp:04X} at column {col}")
            if is_self:
                continue
            if ext in (".yml", ".yaml"):
                # escapes in double-quoted YAML strings ("\\u202e") are decoded by every YAML parser
                for q in DQ_STRING_RE.finditer(line):
                    for e in YAML_ESCAPE_RE.finditer(q.group(1)):
                        x = e.group(1)
                        cp = escape_cp(x)
                        cp = {"L": 0x2028, "P": 0x2029}.get(x) if cp is None else cp
                        kind = hidden_name(cp) if cp is not None else None
                        if kind:
                            rep.error("hidden-char", where, f"escaped {kind} character U+{cp:04X} ('\\{x}') "
                                      "in a double-quoted YAML string")
            code, com = masks[n - 1]
            if markup and is_comment_start(line, code, com):
                if in_skills:
                    rep.soft("html-comment", where, "HTML comment in skills/ (hidden from readers, seen by agents)")
                elif f == "README.md":
                    (rep.error if rep.public else rep.warn)(
                        "html-comment", where, "HTML comment in README.md (internal notes; removed before going public)")
            if PIPE_TO_SHELL_RE.search(line):
                rep.error("pipe-to-shell", where, "download piped into a shell (curl/wget ... | sh)")
            if TREE_RE.search(line):
                rep.error("tree-link", where, "github.com/<owner>/<repo>/tree/ link: robots.txt blocks /tree/; link the repository root or /blob/")
            for m in TRACE_RE.finditer(line):
                if allow_dataforseo and m.group(0) == "native__dataforseo":
                    continue
                rep.error("internal-trace", where, f"internal trace '{m.group(0)}'")
            for m in RYZE_SCHEMELESS_RE.finditer(line):
                if not com[m.start()]:
                    rep.error("ryze-https", where, f"get-ryze.ai link must start with https://: {m.group(0)}")
            for m in RYZE_RE.finditer(line):
                if com[m.start()]:
                    continue  # inside an HTML comment: not a link a reader can click
                if code[m.start()] and not in_skills:
                    continue  # code blocks are not labelled (BLUEPRINT 2.2); in skills/ the agent may copy them
                u = strip_url(m.group(1))
                if not u.lower().startswith("http"):
                    if line[m.end():m.end() + 2] == "](":
                        continue  # bare host used as the visible text of a markdown link
                    if re.fullmatch(r"get-ryze\.ai", u, re.I):
                        continue  # the domain named in prose ("every link to get-ryze.ai ..."), not a link
                    if re.match(r"tests/[^/]+/evals/", f):
                        continue  # eval criteria name addresses as text
                check_ryze_link(u, where, rep, ctx)
            if ext in (".md", ".markdown"):
                found = [(m.start(), next(g for g in m.groups() if g is not None))
                         for r in LOCAL_LINK_RES for m in r.finditer(line)]
                for start, raw_t in sorted(found):
                    if code[start] or com[start]:
                        continue
                    t = raw_t.strip().strip("<>").replace("&amp;", "&")
                    if re.match(r"^(?:[a-z][a-z0-9+.-]*:|#|//)", t, re.I) or "{{" in t:
                        continue
                    t = re.split(r"[#?]", t, maxsplit=1)[0]
                    if not t:
                        continue
                    target = os.path.normpath(os.path.join(root, os.path.dirname(f), unquote(t)))
                    if t.endswith("/") or os.path.isdir(target):
                        rep.error("folder-link", where, f"relative link to a folder '{raw_t}': GitHub turns it "
                                  "into a /tree/ address (blocked by robots.txt); link a file such as README.md")
                    elif not os.path.isfile(target):
                        rep.soft("broken-relative-link", where, f"relative link to a file that does not exist: {raw_t}")
        if is_self:
            continue
        if left_open:
            rep.error("html-comment", f, "HTML comment '<!--' is never closed: everything after it is hidden")
        for m in PLACEHOLDER_RE.finditer(text):
            inner = m.group(1).strip()
            n = text.count("\n", 0, m.start()) + 1
            where = f"{f}:{n}"
            shown = " ".join(m.group(0).split())
            if len(shown) > 120:
                shown = shown[:117] + "..."
            if inner in DOC_MENTIONS:
                continue
            if "{{" in inner:
                rep.soft("placeholder", where, f"unfilled placeholder inside {shown}")
            elif inner.startswith(("LIVE:", "CHECK:")):
                if not rep.template and is_visible_page(f):
                    rep.error("marker-visible", where, f"{shown} is visible to readers; move it to {CHECKLIST_REL}")
                elif rep.template:
                    rep.warn("marker", where, shown)
                    rep.markers.append(f"{where}: {shown}")
                else:
                    rep.marker(where, shown)
            elif rep.template:
                if m.group(0) != REPO_PLACEHOLDER:
                    rep.warn("placeholder", where, shown)
            else:
                rep.error("placeholder", where, f"unfilled placeholder {shown}")


def is_visible_page(f):
    """Pages a visitor reads first: no LIVE/CHECK markers there, open work goes to PUBLISHING-CHECKLIST.md."""
    return f in ("README.md", "connector/README.md") or (f.startswith("examples/") and f.endswith((".md", ".markdown")))


def check_publishing_checklist(root, rep, files):
    """Every open "- [ ] ..." line of PUBLISHING-CHECKLIST.md is a marker (an error with --public)."""
    if rep.template or CHECKLIST_REL not in files:
        return
    text = read_text(root, CHECKLIST_REL) or ""
    fence = False
    for n, line in enumerate(text.split("\n"), 1):
        if re.match(r"\s*(`{3,}|~{3,})", line):
            fence = not fence
            continue
        m = None if fence else CHECKLIST_OPEN_RE.match(line)
        if m:
            shown = " ".join(m.group(1).split())
            rep.marker(f"{CHECKLIST_REL}:{n}", "open item: " + (shown[:107] + "..." if len(shown) > 110 else shown))


def check_utm_duplicates(rep, ctx):
    for content, where in sorted(ctx["contents"].items()):
        if len(where) > 1:
            rep.error("utm-duplicate", "", f"utm_content '{content}' is used in {len(where)} files: {', '.join(sorted(where))}")


def collect_urls(root, f):
    text = read_text(root, f) or ""
    out = []
    for n, line in enumerate(text.split("\n"), 1):
        for m in URL_RE.finditer(line):
            out.append((strip_url(m.group(0)), f"{f}:{n}"))
    return out


def check_allowed_links(root, rep, files, template=False):
    allowed_by_skill, allowed_all = {}, set()
    for f in files:
        if re.fullmatch(r"skills/[^/]+/references/links\.md", f):
            s = f.split("/")[1]
            urls = {norm_url(u) for u, _ in collect_urls(root, f)}
            allowed_by_skill.setdefault(s, set()).update(urls)
            allowed_all |= urls
        elif re.fullmatch(r"skills/[^/]+/SKILL\.md", f):
            # Ryze links of the skill itself are allowed too (links.md does not repeat them on purpose).
            s = f.split("/")[1]
            urls = {norm_url(u) for u, _ in collect_urls(root, f) if RYZE_HOST_RE.search(urlsplit(u).netloc)}
            allowed_by_skill.setdefault(s, set()).update(urls)
            allowed_all |= urls
    targets = [f for f in files if (f.startswith("examples/") and f.endswith(".md"))
               or re.fullmatch(r"tests/[^/]+/expected\.md", f)
               or re.fullmatch(r"skills/[^/]+/SKILL\.md", f)
               or (re.fullmatch(r"skills/[^/]+/references/[^/]+\.md", f) and not f.endswith("/links.md"))]
    for f in targets:
        urls = collect_urls(root, f)
        if not urls:
            continue
        skill = f.split("/")[1] if f.startswith(("tests/", "skills/")) else None
        allowed = allowed_by_skill.get(skill, set()) if skill else allowed_all
        need = [skill] if skill else sorted({x.split("/")[1] for x in files if re.match(r"skills/[^/]+/", x)})
        if any(f"skills/{k}/references/links.md" not in files for k in need):
            continue  # the missing allow-list is reported as file-missing
        if not allowed:
            rep.error("link-not-allowed", f, "has links but no allow-list (skills/<skill>/references/links.md) for it")
            continue
        for u, where in urls:
            if "{{" in u and template:
                continue
            if norm_url(u) not in allowed:
                rep.error("link-not-allowed", where, f"link not in the skill's references/links.md: {u}")


def git(root, *args):
    r = subprocess.run(["git", "-C", root] + list(args), capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.strip() or f"git {' '.join(args)} failed")
    return r.stdout


def check_base(root, rep, base, data):
    try:
        prefix = git(root, "rev-parse", "--show-prefix").strip()
        changed = git(root, "diff", "--name-only", f"{base}...HEAD", "--", ".").split("\n")
    except RuntimeError as e:
        rep.error("base", "", f"cannot compare with {base}: {e}")
        return
    changed = [c[len(prefix):] for c in changed if c and c.startswith(prefix)]
    if not any(c.startswith("skills/") for c in changed):
        print(f"INFO no changes in skills/ since {base}")
        return
    plugin = data.get(".claude-plugin/plugin.json")
    now = plugin.get("version") if isinstance(plugin, dict) else None
    try:
        old = json.loads(git(root, "show", f"{base}:{prefix}.claude-plugin/plugin.json")).get("version")
    except (RuntimeError, ValueError, AttributeError):
        old = None
        print(f"INFO .claude-plugin/plugin.json not readable at {base}; version bump not compared")
    if old is not None and now == old:
        rep.error("version-bump", ".claude-plugin/plugin.json", f"skills/ changed but version is still {now}; raise it")
    if ".github/CHANGELOG.md" not in changed:
        rep.error("changelog", ".github/CHANGELOG.md", "skills/ changed but CHANGELOG.md has no new entry")


# ---------- link opening (weekly job) ----------

SKIP_LINK_HOSTS = {"localhost", "127.0.0.1", "example.com", "www.example.com"}


def open_url(u, timeout, retries):
    """Returns (status, detail): 'ok', 'broken' or 'unknown' (blocked or rate-limited, not proof of breakage)."""
    last = ""
    for attempt in range(retries + 1):
        for method in ("HEAD", "GET"):
            req = urllib.request.Request(u, method=method, headers={
                "User-Agent": "Mozilla/5.0 (compatible; repo-link-check/1.0)", "Accept": "*/*"})
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    return "ok", str(r.status)
            except urllib.error.HTTPError as e:
                last = f"HTTP {e.code}"
                if e.code in (404, 410):
                    if method == "GET":
                        return "broken", last
                    continue
                if e.code in (401, 403, 429) and method == "GET":
                    return "unknown", last
            except Exception as e:  # DNS, timeout, TLS
                last = type(e).__name__ + ": " + str(e)[:120]
        time.sleep(2 * (attempt + 1))
    return "broken", last


MARKER_SPAN_RE = re.compile(r"\{\{\s*(?:LIVE|CHECK):.*?\}\}", re.S)


def check_links(root, files, timeout, retries, summary, skip_prefixes=()):
    seen, skipped = {}, 0
    for f in files:
        # eval files hold regular expressions and deliberately invented addresses, not links
        if f == SELF_REL or f.startswith(".github/") or re.match(r"tests/[^/]+/evals/", f):
            continue
        text = MARKER_SPAN_RE.sub(lambda m: "\n" * m.group(0).count("\n"), read_text(root, f) or "")
        for n, line in enumerate(text.split("\n"), 1):
            for m in URL_RE.finditer(line):
                u, where = strip_url(m.group(0)), f"{f}:{n}"
                host = urlsplit(u).hostname or ""
                if "{{" in u or "." not in host or host in SKIP_LINK_HOSTS or NO_UTM_RE.match(u):
                    continue
                if any(u.lower().startswith(p.lower()) for p in skip_prefixes if p):
                    skipped += 1
                    continue
                # Opened without utm_* labels, so the weekly check does not show up as GitHub visits in analytics.
                seen.setdefault(norm_url(u), []).append(where)
    if skipped:
        print(f"INFO skipped {skipped} link(s) by --skip-prefix (e.g. the repository's own pages while it is private)")
    if not seen:
        print("ERROR [nothing-checked] no external links found: a check that checks nothing fails")
        return 1
    broken, unknown = [], []
    for u in sorted(seen):
        status, detail = open_url(u, timeout, retries)
        print(f"{status.upper():8} {detail:10} {u}")
        if status == "broken":
            broken.append((u, detail))
        elif status == "unknown":
            unknown.append((u, detail))
    lines = [f"Checked {len(seen)} external links: {len(broken)} broken, {len(unknown)} could not be verified "
             "(blocked or rate-limited; not counted as broken).", ""]
    if broken:
        lines += ["| Broken link | Result | Where |", "|---|---|---|"]
        lines += [f"| {u} | {d.replace('|', '/')} | {', '.join(seen[u][:3])} |" for u, d in broken]
    if unknown:
        lines += ["", "Could not verify:", ""] + [f"- {u} ({d})" for u, d in unknown]
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))
    return 1 if broken else 0


def write_summary(path, rep):
    out = ["## Repository check", "",
           f"Errors: {len(rep.errors)}, warnings: {len(rep.warnings)}, LIVE/CHECK markers: {len(rep.markers)}", ""]
    if rep.markers:
        out += ["### LIVE/CHECK markers (must be resolved before the repository goes public)", ""]
        out += [f"- `{m}`" for m in rep.markers] + [""]
    if rep.errors:
        out += ["### Errors", ""] + [f"- {e}" for e in rep.errors] + [""]
    if rep.warnings:
        out += ["### Warnings", ""] + [f"- {w}" for w in rep.warnings] + [""]
    with open(path, "a", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")


def origin_name(root):
    """Repository name from 'git remote get-url origin', if the folder is a clone."""
    try:
        if os.path.realpath(git(root, "rev-parse", "--show-toplevel").strip()) != os.path.realpath(root):
            return ""
        url = git(root, "remote", "get-url", "origin").strip()
    except (RuntimeError, OSError):
        return ""
    return re.sub(r"\.git$", "", url.rstrip("/").split("/")[-1].split(":")[-1])


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a Ryze AI skill repository.")
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--public", action="store_true", help="LIVE/CHECK markers are errors (or env RYZE_PUBLIC=true)")
    ap.add_argument("--template", action="store_true", help="blueprint mode: {{...}} are warnings")
    ap.add_argument("--repo-name", help="repository name expected in utm_campaign")
    ap.add_argument("--base", help="git ref to compare with (pull request mode)")
    ap.add_argument("--allow-dataforseo", action="store_true", help="SEO repositories that really use DataForSEO")
    ap.add_argument("--check-links", action="store_true", help="only open every external link")
    ap.add_argument("--skip-prefix", action="append", default=[],
                    help="with --check-links: do not open links starting with this (repeatable)")
    ap.add_argument("--timeout", type=float, default=15)
    ap.add_argument("--retries", type=int, default=2)
    ap.add_argument("--summary", help="append a Markdown summary to this file")
    a = ap.parse_args(argv)

    root = os.path.abspath(a.root)
    if not os.path.isdir(root):
        print(f"ERROR [nothing-checked] {a.root} is not a folder")
        return 1
    files = list(walk(root, a.template))
    if a.check_links:
        return check_links(root, files, a.timeout, a.retries, a.summary, a.skip_prefix)

    public = a.public or os.environ.get("RYZE_PUBLIC", "").strip().lower() == "true"
    rep = Report(public=public, template=a.template)
    repo = a.repo_name or (os.environ.get("GITHUB_REPOSITORY", "").split("/")[-1]) or origin_name(root) \
        or os.path.basename(root)
    ctx = {"repo": repo, "contents": {}}
    print(f"Checking {root} (repository name '{repo}'; mode: "
          f"{'template' if a.template else 'public' if public else 'private'})")

    skills = check_structure(root, rep, files)
    data = check_json_files(root, rep, files)
    check_manifests(root, rep, data)
    pj = data.get(".claude-plugin/plugin.json")
    check_skills(root, rep, skills, pj.get("version") if isinstance(pj, dict) else None)
    check_tests(root, rep, files, data)
    check_text_files(root, rep, files, ctx, a.allow_dataforseo)
    check_publishing_checklist(root, rep, files)
    check_utm_duplicates(rep, ctx)
    check_allowed_links(root, rep, files, a.template)
    if a.base:
        check_base(root, rep, a.base, data)

    print(f"\n{len(rep.errors)} error(s), {len(rep.warnings)} warning(s), {len(rep.markers)} LIVE/CHECK marker(s)")
    if rep.markers and not public and not a.template:
        print("Markers are allowed while the repository is private; they fail with --public / RYZE_PUBLIC=true.")
    if a.summary:
        write_summary(a.summary, rep)
    return 1 if rep.errors else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:  # output piped into e.g. "grep -q" that stopped reading
        sys.exit(1)
