"""Tests of mediawiki_tools.scribunto.

They need lupa and a cached Scribunto lualib (<data>/scribunto/<version>/lualib, fetched by the first
real use); without them the tests are skipped. Modules come from a dict, so no DB is needed, except
for the last tests, which use the English Wiktionary DB when it exists.
"""
import pytest

pytest.importorskip("lupa")

from mediawiki_tools import paths
from mediawiki_tools.scribunto import Scribunto, ScribuntoError, lualib_dir, mediawiki_version

LUALIBS = sorted(paths.scribunto_dir().glob("*/lualib"))
pytestmark = pytest.mark.skipif(not LUALIBS, reason="no cached Scribunto lualib")

MODULES = {
    "t": """
local p = {}
function p.add(a, b) return a + b end
function p.tbl() return {1, 2, {x = "y"}} end
function p.err() error("boom") end
function p.upper(s) return mw.ustring.upper(s) end
function p.req() return require("Module:sub/u").v end
function p.missing() return package.loaders[2]("Module:none") == nil end
function p.title()
    local t = mw.title.getCurrentTitle()
    return table.concat({t.nsText, t.text, t.subpageText, tostring(t.namespace)}, "|")
end
function p.args(frame)
    local parent = frame:getParent().args
    return table.concat({frame.args[1] or "", parent[1] or "", parent[2] or "", parent.k or ""}, "|")
end
function p.page() return mw.loadData("Module:page").name end
function p.lang(s)
    local l = mw.getContentLanguage()
    return l:getCode() .. "|" .. l:ucfirst(s) .. "|" .. l:lcfirst(l:uc(s))
end
return p
""",
    "sub/u": 'return {v = "U"}',
    "page": "return {name = mw.title.getCurrentTitle().text}",
}


def make(**kw):
    return Scribunto(source=MODULES.get, lualib=LUALIBS[-1], **kw)


@pytest.fixture(scope="module")
def lua():
    return make()


def test_call(lua):
    assert lua.call("t", "add", 2, 3) == 5
    assert lua.call("t", "upper", "ǽsc") == "ǼSC"
    assert lua.call("t", "req") == "U"


def test_table_result(lua):
    assert lua.call("t", "tbl") == [1, 2, {"x": "y"}]


def test_missing_module(lua):
    assert lua.call("t", "missing") is True
    with pytest.raises(ScribuntoError):
        lua.call("none", "f")


def test_error(lua):
    with pytest.raises(ScribuntoError) as e:
        lua.call("t", "err")
    assert "boom" in str(e.value) and "stack traceback" not in str(e.value)


def test_invoke_args(lua):
    assert lua.invoke("t", "args", "p", "a", None, k="v", invoke_args=["i"]) == "i|a||v"
    assert lua.invoke("t", "args", "p", "a", "b") == "|a|b|"


def test_title(lua):
    assert lua.invoke("t", "title", "word") == "|word|word|0"
    # namespace prefixes are resolved; subpages only outside the main namespace
    assert lua.invoke("t", "title", "Module:x/y") == "Module|x/y|y|828"
    assert lua.invoke("t", "title", "a/b") == "|a/b|a/b|0"


def test_content_language(lua):
    assert lua.call("t", "lang", "éa") == "en|Éa|éA"


def test_per_page():
    lua = make(per_page=("Module:page",))
    assert lua.invoke("t", "page", "one") == "one"
    assert lua.invoke("t", "page", "two") == "two"
    lua = make(per_page=())
    assert lua.invoke("t", "page", "one") == "one"
    assert lua.invoke("t", "page", "two") == "one"  # loadData keeps the first page's data


# --- with the English Wiktionary DB ---

needs_db = pytest.mark.skipif(not paths.db_path("enwiktionary").exists(), reason="no enwiktionary DB")


@needs_db
def test_mediawiki_version():
    v = mediawiki_version(paths.open_db("enwiktionary"))
    assert v[0].isdigit() and "." in v


@needs_db
def test_wiktionary_modules(tmp_path):
    db = paths.open_db("enwiktionary")
    lualib = lualib_dir(mediawiki_version(db), fetch=False)
    if not lualib.is_dir(): pytest.skip("lualib for the dump's MediaWiki version is not cached")
    lua = Scribunto(db=db, cache=tmp_path, lualib=lualib)
    assert lua.call("hi-translit", "tr", "सपना") == "sapnā"
    assert (tmp_path / "hi-translit.lua").exists()           # extracted into the cache
    assert (tmp_path / "string utilities.lua").exists()      # dependencies too
    assert "/ˈbʲe.ɾʲəðʲ/" in lua.invoke("sga-IPA", "show", "beirid")
    assert "/ˈɸʲin̪d̪/" in lua.invoke("sga-IPA", "show", "fer", "fi0nd")


def test_module_file():
    from mediawiki_tools.scribunto import module_file
    assert module_file("string utilities") == "string utilities.lua"
    assert module_file("languages/data/3/s") == "languages/data/3/s.lua"
    assert module_file("R:Bailly/data") == "!r%3A!bailly/data.lua"
    assert module_file("Swadesh/data/prn") == "!swadesh/data/%70rn.lua"
    assert module_file("a./b") == "a%2E/b.lua"
    assert module_file("100%!") == "100%25%21.lua"
    # distinct on case-insensitive file systems
    assert module_file("JSON").lower() != module_file("Json").lower()


@needs_db
def test_wiktionary_helpers():
    from mediawiki_tools.wiktionary import modules
    if not lualib_dir(mediawiki_version(modules.scribunto().db), fetch=False).is_dir():
        pytest.skip("lualib for the dump's MediaWiki version is not cached")
    assert modules.translit("hi", "सपना") == "sapnā"
    assert modules.scribunto() is modules.scribunto()
