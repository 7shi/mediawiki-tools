"""Run wiki Lua modules (Module:...) from a dump outside MediaWiki, with lupa (bundled Lua 5.1).

Wikis generate some content with Scribunto Lua modules ({{sga-IPA}}, automatic transliterations,
...), and dumps contain only the wikitext, not the result. Instead of porting a module (a derivative
work of the wiki's code), this runs the module itself. Nothing from the wiki or from Scribunto is
part of this package; both are fetched at run time into the shared data directory:

    <data>/cache/<wiki>-<date>/lua/<name>.lua   modules from the dump, extracted when first required
                                                (Module:foo/bar -> lua/foo/bar.lua; see module_file()
                                                for the escaping that keeps names portable)
    <data>/scribunto/<version>/lualib/          Scribunto's Lua library (mw.ustring, mw.text, mw.uri),
                                                from the wmf/<version> branch, where <version> is the
                                                MediaWiki version that generated the dump

The environment (harness.lua) is a minimal stand-in for MediaWiki: mw.* covers what the modules in use
need, pages have no content, and parser functions and templates expand to "".

    from mediawiki_tools.scribunto import Scribunto
    lua = Scribunto("enwiktionary")
    lua.call("hi-translit", "tr", "सपना")               # require("Module:hi-translit").tr(...) -> 'sapnā'
    lua.invoke("sga-IPA", "show", "fer", "fi0nd")       # {{sga-IPA|fi0nd}} on the page "fer"

Requires the `lua` extra (`mediawiki-tools[lua]`, which installs lupa).
"""
import importlib, io, os, re, shutil, tarfile, tempfile, urllib.request
from pathlib import Path

from .. import paths

HARNESS = Path(__file__).with_name("harness.lua")
SCRIBUNTO_ARCHIVE = "https://codeload.github.com/wikimedia/mediawiki-extensions-Scribunto/tar.gz/refs/heads/wmf/{}"
# Modules that read the current page name when loaded (English Wiktionary); reloaded when the page changes
PER_PAGE = ("Module:headword/data", "Module:headword/page")


_RESERVED = re.compile(r"(?i)(con|prn|aux|nul|com[0-9¹²³]|lpt[0-9¹²³]|conin\$|conout\$)(\..*)?")


def _pct(c):
    return "".join(f"%{b:02X}" for b in c.encode("utf-8"))


def module_file(name: str) -> str:
    """Relative cache path of Module:<name> (with `/` for subpages), the same on every OS.

    Page names are case-sensitive and may contain characters that Windows does not allow, so each
    `/`-separated part is escaped to stay distinct and valid on Windows and on case-insensitive file
    systems (macOS):
    - an uppercase letter X becomes `!x` (as in Go's module cache): `JSON` -> `!j!s!o!n`, `Json` -> `!json`
    - `%`, `!`, `<>:"\\|?*` and control characters become %XX (UTF-8): `R:Bailly` -> `!r%3A!bailly`
    - a trailing `.` or space, the first character of a reserved device name (`prn` -> `%70rn`), and
      `.`/`..`/empty parts are escaped too
    """
    parts = []
    for seg in name.split("/"):
        out = []
        for c in seg:
            if c in '%!<>:"\\|?*' or ord(c) < 0x20 or ord(c) == 0x7F:
                out.append(_pct(c))
            elif c.isupper():
                lo = c.lower()
                out.append("!" + lo if len(lo) == 1 and lo.upper() == c else _pct(c))
            else:
                out.append(c)
        if out and out[-1] in (".", " "): out[-1] = _pct(out[-1])
        seg = "".join(out)
        if seg in ("", ".", "..") or _RESERVED.fullmatch(seg):
            seg = (_pct(seg[0]) + seg[1:]) if seg else "%"
        parts.append(seg)
    return "/".join(parts) + ".lua"


class ScribuntoError(Exception):
    """An error raised by Lua code (the message without the Lua stack traceback)."""


def mediawiki_version(db) -> str:
    """MediaWiki version that generated the dump of `db` (`<generator>` of siteinfo, e.g. '1.47.0-wmf.4')."""
    generator = db.pages(0).find("siteinfo/generator").text
    m = re.fullmatch(r"MediaWiki (\S+)", generator.strip())
    if not m: raise ValueError(f"unknown generator: {generator}")
    return m[1]


def lualib_dir(version: str, fetch=True) -> Path:
    """Scribunto's lualib for a MediaWiki version, downloaded from the wmf/<version> branch if missing."""
    out = paths.scribunto_dir() / version / "lualib"
    if out.is_dir() or not fetch: return out
    url = SCRIBUNTO_ARCHIVE.format(version)
    with urllib.request.urlopen(url) as r: data = r.read()
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(dir=out.parent))
    try:
        with tarfile.open(fileobj=io.BytesIO(data), mode="r:gz") as tar:
            members = []
            for m in tar.getmembers():
                # <top>/includes/Engines/LuaCommon/lualib/... (older versions: includes/engines/...)
                i = m.name.find("/LuaCommon/lualib/")
                if i < 0 or not (m.isfile() or m.isdir()): continue
                m.name = m.name[i + len("/LuaCommon/lualib/"):]
                if m.name: members.append(m)
            if not members: raise RuntimeError(f"no lualib in {url}")
            tar.extractall(tmp, members=members, filter="data")
        try:
            tmp.rename(out)
        except OSError:  # created meanwhile by another process
            if not out.is_dir(): raise
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
    return out


class Scribunto:
    """A Lua runtime with a Scribunto-like environment for the modules of one wiki's dump.

    wiki      wiki name of the DB (`paths.open_db`)
    runtime   lupa module: "lua51" (as Scribunto) or "luajit21" (5.1-compatible, 2-3 times faster)
    db        an open `mediawiki.DB` instead of `paths.open_db(wiki)`
    cache     directory of extracted modules (default: `<cache_dir(wiki)>/lua`)
    lualib    Scribunto's lualib directory (default: the one for the dump's MediaWiki version)
    source    function(name) -> module source or None, instead of reading the DB (no cache is written)
    per_page  modules reloaded when the current page changes
    """

    def __init__(self, wiki="enwiktionary", *, runtime="lua51", db=None, cache=None, lualib=None,
                 source=None, per_page=PER_PAGE):
        self.lupa = importlib.import_module("lupa." + runtime)
        self.wiki = wiki
        self._db = db
        self._source = source
        self.cache = Path(cache) if cache else None if source else paths.cache_dir(wiki) / "lua"
        self.absent = set()
        if lualib is None: lualib = lualib_dir(mediawiki_version(self.db))
        namespaces = {0: ""}
        if source is None:
            namespaces.update({k: v for k, v in self.db.ns.items() if v})
            self.module_ns = self.db.ns.get(828) or "Module"
        else:
            namespaces.update({10: "Template", 828: "Module"})
            self.module_ns = "Module"
        self.rt = self.lupa.LuaRuntime(unpack_returned_tuples=True)
        init = self.rt.execute(HARNESS.read_text(encoding="utf-8"))
        self.api = init(self.rt.table_from({
            "lualib": Path(lualib).as_posix().rstrip("/") + "/",  # Lua accepts / on Windows too
            "source": self.source,
            "namespaces": self.rt.table_from(namespaces),
            "lang": (re.match(r"[a-z-]+?(?=wik)", wiki) or ["en"])[0],
            "per_page": self.rt.table_from(list(per_page)),
        }))

    @property
    def db(self):
        if self._db is None: self._db = paths.open_db(self.wiki)
        return self._db

    def source(self, name):
        """Source of Module:<name>; extracted from the DB into the cache on first use. None if absent."""
        if self._source is not None: return self._source(name)
        path = self.cache / module_file(name)
        if path.exists():
            with open(path, encoding="utf-8", newline="") as f: return f.read()
        if name in self.absent: return None
        page = self.db[f"{self.module_ns}:{name}"]
        if page is None or not page.text:
            self.absent.add(name)
            return None
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
        with open(tmp, "w", encoding="utf-8", newline="") as f: f.write(page.text)  # no \r\n on Windows
        os.replace(tmp, path)
        return page.text

    def call(self, module, func, *args):
        """require("Module:<module>")[func](*args). Lua tables are returned as dicts or lists."""
        return self._run(self.api.call, module, func, *args)

    def invoke(self, module, func, title, *args, invoke_args=None, **named):
        """{{#invoke:<module>|<func>}} on the page `title`, called from a template with the arguments
        `args` (1, 2, ...; None leaves one out) and `named`. `invoke_args` are the #invoke's own arguments
        (a list, dict or None)."""
        parent = {i: a for i, a in enumerate(args, 1) if a is not None}
        parent.update(named)
        if isinstance(invoke_args, (list, tuple)):
            invoke_args = {i: a for i, a in enumerate(invoke_args, 1)}
        return self._run(self.api.invoke, module, func, title,
                         self.rt.table_from(invoke_args or {}), self.rt.table_from(parent))

    def _run(self, f, *args):
        try:
            return self._py(f(*args))
        except self.lupa.LuaError as e:
            raise ScribuntoError(str(e).split("\nstack traceback:")[0]) from None

    def _py(self, v):
        if self.lupa.lua_type(v) != "table": return v
        d = {k: self._py(x) for k, x in v.items()}
        if all(type(k) is int for k in d) and sorted(d) == list(range(1, len(d) + 1)):
            return [d[i] for i in range(1, len(d) + 1)]
        return d
