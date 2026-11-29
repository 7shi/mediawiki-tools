"""Common location of dumps and DBs.

Dumps and DBs are shared by multiple projects, so their location is decided here in one place:
MEDIAWIKI_TOOLS_DATA if set, otherwise ~/.local/share/mediawiki-tools.

    <data>/downloads/<wiki>-<date>-pages-articles-multistream.xml.bz2
    <data>/db/<wiki>/<wiki>.db         (intermediate TSVs and collect-lang output go in the same directory)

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

def open_db(wiki: str):
    from .mediawiki import DB
    return DB(str(db_path(wiki)))
