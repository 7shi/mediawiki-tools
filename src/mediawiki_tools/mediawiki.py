import argparse, bz2, functools, html, io, os, signal, sqlite3, sys, xml.etree.ElementTree as ET

from . import mediawiki_parse

class DB:
    def __init__(self, db):
        with open(db, "rb") as f: pass
        self.conn   = sqlite3.connect(db)
        self.cur    = self.conn.cursor()
        self.target = mediawiki_parse.resolve_target(db, self.setting("target"))
        self.ns     = {}
        self.max    = self.cur.execute("SELECT MAX(id ) FROM pages  ").fetchone()[0]
        self.bmax   = self.cur.execute("SELECT MAX(sid) FROM streams").fetchone()[0] - 1
        for ns in self.pages(0).find("siteinfo/namespaces"):
            key = ns.get("key")
            if key: self.ns[int(key)] = ns.text

    def setting(self, key: str) -> str:
        result = self.cur.execute(
            "SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
        if not result: raise Exception(f'Can not find "{key}" in DB.')
        return result[0]

    @functools.lru_cache
    def langcode(self, code):
        result = self.cur.execute(
            "SELECT name FROM langcode WHERE code = ?", (code,)).fetchone()
        return result[0] if result else None

    @functools.lru_cache
    def langid(self, lang):
        result = self.cur.execute(
            "SELECT lid FROM langname WHERE name = ?", (lang,)).fetchone()
        return result[0] if result else None

    @functools.lru_cache(maxsize=10000)
    def index_block(self, title):
        result = self.cur.execute(
            "SELECT id, sid FROM pages WHERE title = ?", (title,)).fetchone()
        return result if result else (None, None)

    @functools.lru_cache(maxsize=10000)
    def block_title(self, id):
        result = self.cur.execute(
            "SELECT sid, title FROM pages WHERE id = ?", (id,)).fetchone()
        return result if result else (None, None)

    def templates(self):
        return {title: html.unescape(include)
                for title, include in self.cur.execute(
                    "SELECT title, include FROM templates").fetchall()}

    @functools.lru_cache(maxsize=1000)
    def pages(self, blockid):
        result = self.cur.execute(
            "SELECT spos, slen FROM streams WHERE sid = ?", (blockid,)).fetchone()
        if not result: return None
        start, length = result
        with open(self.target, "rb") as f:
            f.seek(start)
            block = f.read(length)
        data = bz2.decompress(block)
        xml = data.decode(encoding="utf-8")
        if blockid == 0: xml = xml[xml.find("\n"):]
        xml = "<mediawiki>" + xml + "</mediawiki>"
        return ET.fromstring(xml)

    @functools.lru_cache(maxsize=10000)
    def __getitem__(self, id_or_title):
        if type(id_or_title) is int:
            id = id_or_title
            block, title = self.block_title(id)
        else:
            title = id_or_title
            id, block = self.index_block(title)
        if not block: return None
        return Page(self, self.pages(block).find("page/[id='%s']" % id), id, title)

class Page:
    def __init__(self, db, page, id=None, title=None):
        self.id        = id or int(page.find("id"   ).text)
        self.title     = title or  page.find("title").text
        self.xml       = page
        self.text      = page.find("revision/text").text or ""
        self.ns        = int(page.find("ns").text)
        self.namespace = db.ns[self.ns]

def to_xml(elem):
    with io.BytesIO() as f:
        tree = ET.ElementTree(elem)
        tree.write(f, encoding="utf-8")
        return f.getvalue().decode(encoding="utf-8")

HELP = "look up a page from a seek index (see its own -h)"

def build_parser(add_help=True):
    parser = argparse.ArgumentParser(
        prog="mediawiki-tools mediawiki", description=HELP, add_help=add_help)
    parser.add_argument("db", help="DB file, or a wiki name (enwiktionary) for its DB in the common location")
    parser.add_argument("title", nargs="?", help="page title (or id with -i)")
    parser.add_argument("-o", dest="output", metavar="file", help="output to file")
    parser.add_argument("-x", dest="xml", action="store_true", help="XML <page>")
    parser.add_argument("-s", dest="siteinfo", action="store_true", help="XML <siteinfo>")
    parser.add_argument("-i", dest="idmode", action="store_true", help="search by id")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--raw", dest="raw", action="store_true",
                        help="output the page text as-is, without expanding templates/links")
    group.add_argument("--strip", dest="strip", action="store_true",
                        help="expand templates/links and strip markup down to plain text")
    parser.add_argument("-t", dest="timeout", type=float, metavar="SEC",
                         help="abort if expansion takes longer than SEC seconds")
    return parser

def run(args):
    if not args.siteinfo and args.title is None:
        sys.stderr.write("mediawiki: error: title required unless -s is given\n")
        exit(2)

    from .paths import resolve_db
    db = DB(resolve_db(args.db))
    if args.siteinfo:
        text = to_xml(db.pages(0))
    else:
        page = db[int(args.title) if args.idmode else args.title]
        if not page:
            print("page not found:", args.title)
            exit(1)
        text = to_xml(page.xml) if args.xml else page.text
        if not args.xml and not args.raw:
            templates = db.templates()
            if args.timeout:
                def on_timeout(signum, frame):
                    raise TimeoutError(f"expansion exceeded {args.timeout}s")
                signal.signal(signal.SIGALRM, on_timeout)
                signal.setitimer(signal.ITIMER_REAL, args.timeout)
            try:
                text = html.unescape(text)
                text = (mediawiki_parse.strip if args.strip else mediawiki_parse.replace)(templates, text)
            except TimeoutError as e:
                print(e, file=sys.stderr)
                exit(1)
            finally:
                if args.timeout:
                    signal.setitimer(signal.ITIMER_REAL, 0)
    if text and not text.endswith("\n"): text += "\n"
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        sys.stdout.write(text)

def main(argv):
    run(build_parser().parse_args(argv))

if __name__ == "__main__":
    main(sys.argv[1:])
