import argparse, sqlite3, sys, unicodedata

HELP = "aggregate title prefixes, or search titles ignoring diacritics"

# Letters folded to ASCII before diacritics are removed
FOLD = {"þ": "th", "Þ": "Th", "ð": "dh", "Ð": "Dh", "æ": "ae", "Æ": "Ae", "ǣ": "ae", "œ": "oe",
        "ŋ": "ng", "ƕ": "hw", "ß": "ss", "ə": "e", "ʷ": "w", "ʰ": "h", "₁": "1", "₂": "2", "₃": "3",
        "ʔ": "", "ł": "l", "ı": "i", "ø": "o"}

def key(s):
    """Search key: no diacritics, lowercase, without `·`, `*`, hyphens and spaces. Modifier letters
    other than those in FOLD (the Proto-Balto-Slavic acute register ˀ, ʲ, ː, ...) are dropped too."""
    s = unicodedata.normalize("NFC", s)
    s = "".join(FOLD.get(c, c) for c in s)
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c) and unicodedata.category(c) not in ("Lm", "Sk"))
    return "".join(c for c in s.lower() if c not in "·*-‑ ")

def build_parser(add_help=True):
    parser = argparse.ArgumentParser(
        prog="mediawiki-tools search-title", description=HELP, add_help=add_help)
    parser.add_argument("db", help="DB file, or a wiki name (enwiktionary) for its DB in the common location")
    parser.add_argument("terms", nargs="*", metavar="TERM",
                        help="terms to search (the search keys of the titles are stored per dump; the first "
                             "search builds them, about a minute for the English Wiktionary); "
                             "without terms, prefix counts are written to search-title.tsv")
    parser.add_argument("-l", "--lang", metavar="LANGUAGE",
                        help="restrict to pages with this level-2 heading (Wiktionary language), "
                             "or to titles under a prefix such as 'Reconstruction:Proto-Celtic'; "
                             "a reconstructed language may be given by name or code (Proto-Celtic, cel-pro)")
    return parser

def has_prefix(conn, prefix):
    return conn.execute("SELECT 1 FROM pages WHERE title >= ? AND title < ? LIMIT 1",
                        (prefix, prefix[:-1] + "0")).fetchone() is not None

def resolve_lang(conn, lang, db=None):
    """`lang` as given to -l: a level-2 heading, or a 'Prefix:Name' title prefix. A name or code
    of a reconstructed language (Proto-Balto-Slavic, ine-bsl-pro) becomes 'Reconstruction:<name>'."""
    if ":" in lang or conn.execute("SELECT 1 FROM langname WHERE name = ?", (lang,)).fetchone():
        return lang
    names = [lang]
    if db is not None:
        try:
            from .mediawiki import DB
            from .wiktionary.langs import Languages
            if (name := Languages(DB(db)).name(lang)): names.insert(0, name)
        except Exception:
            pass
    for name in names:
        if has_prefix(conn, f"Reconstruction:{name}/"): return f"Reconstruction:{name}"
        if conn.execute("SELECT 1 FROM langname WHERE name = ?", (name,)).fetchone(): return name
    raise SystemExit(f"language not found: {lang}")

# Version of `key()`: bump it whenever `key()` or FOLD changes, so that stored keys are rebuilt.
KEY_VERSION = 1
KEYS_FILE = "titlekeys.db"
NEAR = 8  # near matches shown when there is no exact one

def fill_keys(kconn, db):
    """Fill the table `keys(key, id)` of `kconn` with the keys of the ns=0 titles of `db`."""
    kconn.execute("CREATE TEMP TABLE raw(key TEXT, id INTEGER)")
    with sqlite3.connect(db) as conn:
        count = conn.execute("SELECT COUNT(*) FROM pages WHERE ns = 0").fetchone()[0]
        def rows():
            for i, (id, title) in enumerate(conn.execute("SELECT id, title FROM pages WHERE ns = 0"), start=1):
                if count >= 100000 and (i % 100000 == 0 or i == count):
                    sys.stderr.write(f"\rbuilding title keys... {i:,} / {count:,}")
                    sys.stderr.flush()
                yield key(title), id
        kconn.executemany("INSERT INTO raw VALUES (?, ?)", rows())
        if count >= 100000: sys.stderr.write("\n")
    kconn.execute("CREATE TABLE keys(key TEXT, id INTEGER, PRIMARY KEY(key, id)) WITHOUT ROWID")
    kconn.execute("INSERT INTO keys SELECT key, id FROM raw ORDER BY key, id")
    kconn.execute("DROP TABLE raw")

def keys_path(db):
    """The file of the stored keys of `db` (in the cache directory of its dump), or None for a DB that
    does not record its dump."""
    from . import paths
    try:
        return paths.data_dir() / "cache" / paths.db_dump_name(db) / KEYS_FILE
    except (sqlite3.Error, TypeError):
        return None

def open_keys(db):
    """A connection holding `keys(key, id)` for the ns=0 titles of `db`, attached to `db` as `w`.
    The keys are stored per dump and built on first use (about a minute for the English Wiktionary);
    a DB without a recorded dump gets them in memory."""
    import os
    path = keys_path(db)
    if path is None:
        kconn = sqlite3.connect(":memory:")
        fill_keys(kconn, db)
    else:
        kconn = None
        if path.exists():
            kconn = sqlite3.connect(path)
            try:
                ok = kconn.execute("SELECT value FROM meta WHERE name = 'key_version'").fetchone() == (str(KEY_VERSION),)
            except sqlite3.Error:
                ok = False
            if not ok: kconn.close(); kconn = None
        if kconn is None:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
            tmp.unlink(missing_ok=True)
            try:
                with sqlite3.connect(tmp) as b:
                    fill_keys(b, db)
                    b.execute("CREATE TABLE meta(name TEXT PRIMARY KEY, value TEXT)")
                    b.execute("INSERT INTO meta VALUES ('key_version', ?)", (str(KEY_VERSION),))
                b.close()
                os.replace(tmp, path)  # atomic: a concurrent reader sees the old file or the complete new one
            finally:
                tmp.unlink(missing_ok=True)
            kconn = sqlite3.connect(path)
    kconn.execute("ATTACH DATABASE ? AS w", (str(db),))
    return kconn

def search(db, terms, lang=None):
    """Yield (term, hits). Exact key matches are returned as titles; otherwise up to 8 near prefix
    matches (key at most 2 letters longer, shortest first) prefixed with `~`."""
    with sqlite3.connect(db) as conn:
        if lang: lang = resolve_lang(conn, lang, db)
        if lang and ":" in lang:
            # a title prefix holds few pages: key them here
            prefix = lang.rstrip("/") + "/"
            rows = conn.execute("SELECT title FROM pages WHERE title >= ? AND title < ?",
                                (prefix, prefix[:-1] + "0"))
            titles = {t: t[len(prefix):] for (t,) in rows}
        else:
            titles = None
            lid = None
            if lang:
                r = conn.execute("SELECT lid FROM langname WHERE name = ?", (lang,)).fetchone()
                if not r: raise SystemExit(f"language not found: {lang}")
                lid = r[0]
    if titles is not None:
        idx = {}
        for t, short in titles.items(): idx.setdefault(key(short), []).append(t)
        for w in terms:
            k = key(w)
            hits = idx.get(k, [])
            if not hits:
                near = sorted((len(kk), kk) for kk in idx if kk.startswith(k) and len(kk) <= len(k) + 2)
                hits = ["~" + t for _, kk in near for t in idx[kk]][:NEAR]
            yield w, hits
        return
    kconn = open_keys(db)
    try:
        scope = "" if lid is None else " AND EXISTS (SELECT 1 FROM w.idlang i WHERE i.id = k.id AND i.lid = :lid)"
        exact = ("SELECT p.title FROM keys k JOIN w.pages p ON p.id = k.id WHERE k.key = :k" + scope +
                 " ORDER BY k.id")
        near = ("SELECT p.title FROM keys k JOIN w.pages p ON p.id = k.id"
                " WHERE k.key > :k AND k.key < :end AND length(k.key) <= :n" + scope +
                f" ORDER BY length(k.key), k.key, k.id LIMIT {NEAR}")
        for w in terms:
            k = key(w)
            hits = [t for (t,) in kconn.execute(exact, {"k": k, "lid": lid})]
            if not hits:
                hits = ["~" + t for (t,) in kconn.execute(
                    near, {"k": k, "end": k + "\U0010ffff", "n": len(k) + 2, "lid": lid})]
            yield w, hits
    finally:
        kconn.close()

def run(args):
    from .paths import resolve_db
    db = resolve_db(args.db)
    if args.terms:
        for w, hits in search(db, args.terms, args.lang):
            print(f"{w}\t{' | '.join(hits)}")
        return
    titles = {}
    with open(db, "rb") as f: pass
    with sqlite3.connect(db) as conn:
        cur = conn.cursor()
        count = cur.execute("SELECT COUNT(*) FROM pages").fetchone()[0]
        for i, (id, title) in enumerate(cur.execute(
                "SELECT id, title FROM pages"), start=1):
            if i == 1 or i % 10000 == 0 or i == count:
                sys.stderr.write(f"\rreading `pages`... {i:,} / {count:,}")
                sys.stderr.flush()
            if (i1 := title.find(":")) < 0 or title.find(":", i1 + 1) > i1: continue
            if (i2 := title.find("/")) < 0 or title.find("/", i2 + 1) > i2: continue
            if i1 > i2: continue
            title2 = title[:i2 + 1]
            if not title2 in titles: titles[title2] = 0
            titles[title2] += 1
    sys.stderr.write("\n")
    with open("search-title.tsv", "w", encoding="utf-8") as f:
        for title, count in sorted(titles.items(), key=lambda x: -x[1]):
            if count >= 20:
                f.write(f"{count}\t{title}\n")

def main(argv):
    run(build_parser().parse_args(argv))

if __name__ == "__main__":
    main(sys.argv[1:])
