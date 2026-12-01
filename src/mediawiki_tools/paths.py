"""Common location of dumps and DBs.

Dumps and DBs are shared by multiple projects, so their location is decided here in one place:
MEDIAWIKI_TOOLS_DATA if set, otherwise ~/.local/share/mediawiki-tools.

    <data>/downloads/<wiki>-<date>-pages-articles-multistream.xml.bz2
    <data>/db/<wiki>/<wiki>.db         (intermediate TSVs and collect-lang output go in the same directory)
    <data>/cache/<wiki>-<date>/        (files derived from one dump, e.g. <Language>.etymology.txt,
                                        lua/ for extracted Lua modules, titlekeys.db for search-title)
    <data>/scribunto/<version>/lualib/ (Scribunto's Lua library for a MediaWiki version)

Caches (cache/, scribunto/) can be listed and removed with `mediawiki-tools cache`.

    from mediawiki_tools.paths import open_db
    db = open_db("enwiktionary")
"""
import os
from pathlib import Path

ENV = "MEDIAWIKI_TOOLS_DATA"

def data_dir() -> Path:
    return Path(os.environ.get(ENV) or Path.home() / ".local" / "share" / "mediawiki-tools")

def downloads_dir() -> Path:
    return data_dir() / "downloads"

def db_dir(wiki: str) -> Path:
    return data_dir() / "db" / wiki

def db_path(wiki: str) -> Path:
    return db_dir(wiki) / f"{wiki}.db"

def dump_name(wiki: str) -> str:
    """`<wiki>-<date>` of the dump the DB of `wiki` was built from."""
    return db_dump_name(db_path(wiki))

def db_dump_name(db) -> str:
    """`<wiki>-<date>` of the dump the DB file `db` was built from."""
    import sqlite3
    with sqlite3.connect(db) as conn:
        target = conn.execute("SELECT value FROM settings WHERE key = 'target'").fetchone()[0]
    return os.path.basename(target).removesuffix(".bz2").removesuffix(".xml").removesuffix("-pages-articles-multistream")

def cache_dir(wiki: str) -> Path:
    """Directory for files derived from the current dump of `wiki` (a new dump gets a new directory)."""
    return data_dir() / "cache" / dump_name(wiki)

def scribunto_dir() -> Path:
    """Directory of Scribunto's Lua library, one subdirectory per MediaWiki version."""
    return data_dir() / "scribunto"

def resolve_db(arg: str) -> str:
    """The DB file for a command's DB argument: an existing file, or the name of a wiki whose DB is in the
    common location (`enwiktionary` -> <data>/db/enwiktionary/enwiktionary.db). Exits otherwise, so that
    SQLite does not create an empty file under a mistyped name."""
    import sys
    if Path(arg).is_file(): return arg
    if os.sep not in arg and db_path(arg).is_file(): return str(db_path(arg))
    sys.exit(f"no such DB: {arg} (give a DB file, or a wiki name whose DB is in {data_dir() / 'db'})")

def open_db(wiki: str):
    from .mediawiki import DB
    return DB(str(db_path(wiki)))
