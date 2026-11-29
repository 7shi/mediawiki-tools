import argparse, bz2, io, os, re, sys, xml.etree.ElementTree as ET
from . import mediawiki_parse
from .wiktionary.etymology import extract_etymology

HELP = "collect Wiktionary language sections"

def build_parser(add_help=True):
    parser = argparse.ArgumentParser(
        prog="mediawiki-tools collect-lang", description=HELP, add_help=add_help)
    parser.add_argument("db", help="DB file, or a wiki name (enwiktionary) for its DB in the common location")
    parser.add_argument("langs", nargs="+", metavar="Language")
    parser.add_argument("--etymology", action="store_true",
                        help="keep only Etymology sections (enwiktionary layout); pages without one are dropped."
                             " Output goes to <Language>.etymology.txt")
    parser.add_argument("-o", "--output-dir", default=".", help="output directory (default: current directory)")
    return parser

TITLE = re.compile(r"<!-- <title>(.*)</title> -->")

def read(path):
    """{title: text} of a file written by collect-lang (text as written, blank lines included)."""
    pages, title, buf = {}, None, []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if (m := TITLE.match(line)):
                if title: pages[title] = "".join(buf)
                title, buf = m[1], []
            else:
                buf.append(line)
    if title: pages[title] = "".join(buf)
    return pages

def langtext(args):
    langs, names, target, pos, length, etymology = args
    with open(target, "rb") as f:
        f.seek(pos)
        bz2data = f.read(length)
    pattern = re.compile("==([^=].*)==")
    result = {}
    for lang in langs: result[lang] = []
    for title, ns, id, rd, text in mediawiki_parse.getpages_xml(bz2.decompress(bz2data)):
        if ns != 0: continue
        for lang, text2 in mediawiki_parse.splittext(pattern, text):
            if (l := names.get(lang, None)):
                body = "".join(text2).strip()
                if etymology:
                    body = extract_etymology(body)
                    if not body: continue
                result[l].append((title, body))
    return result

def run(args):
    import concurrent.futures, sqlite3

    from .paths import resolve_db
    args.db = resolve_db(args.db)
    db, langs = args.db, args.langs

    with open(db, "rb") as f: pass
    with sqlite3.connect(db) as conn:
        cur = conn.cursor()

        lids, notfound, names = [], [], {}
        for lang in langs:
            if (result := cur.execute("SELECT lid FROM langname WHERE name = ?", (lang,)).fetchone()):
                lid = result[0]
                lids.append(lid)
                for (name,) in cur.execute("SELECT name FROM langname WHERE lid = ?", (lid,)):
                    names[name] = lang
            else:
                notfound.append(lang)
        if notfound:
            sys.stderr.write(f"not found: {', '.join(notfound)}\n")
            exit(1)

        target = mediawiki_parse.resolve_target(args.db, cur.execute("SELECT value FROM settings WHERE key = 'target'").fetchone()[0])

        sql = """
            SELECT %%s FROM streams
            INNER JOIN pages ON streams.sid = pages.sid
            INNER JOIN idlang ON pages.id = idlang.id
            WHERE lid IN (%s)
            """ % ",".join("?" * len(lids))
        count = cur.execute(sql % "COUNT(*)", lids).fetchone()[0]
        sids = {}
        for i, r in enumerate(cur.execute(sql % "streams.sid, spos, slen", lids), start=1):
            if i == 1 or i % 10000 == 0 or i == count:
                sys.stderr.write(f"\rreading positions... {i:,} / {count:,}")
                sys.stderr.flush()
            if not r[0] in sids:
                sids[r[0]] = r

        sys.stderr.write(f"\noptimizing... {len(sids):,} ->")
        poslens = []
        cur, pos, length = 0, 0, 0
        for sid, r in sorted(sids.items(), key=lambda x:x[0]):
            if cur != sid or length > 10_000_000:
                poslens.append((langs, names, target, pos, length, args.etymology))
                pos = r[1]
                length = 0
            length += r[2]
            cur = sid + 1
        if length: poslens.append((langs, names, target, pos, length, args.etymology))
        sys.stderr.write(f" {len(poslens):,}\n")

    langdata = {}
    for lang in langs: langdata[lang] = []
    with concurrent.futures.ProcessPoolExecutor() as executor:
        for i, result in enumerate(executor.map(langtext, poslens), start=1):
            sys.stderr.write(f"\rreading streams... {i:,} / {len(poslens):,}")
            sys.stderr.flush()
            for lang in langs:
                for r in result[lang]:
                    word = r[0].lower().replace("-", "")
                    langdata[lang].append((word, r))
    sys.stderr.write("\n")

    for lang in langs:
        ld = langdata[lang]
        sys.stderr.write(f"{lang}: {len(ld):,}\n")
        ld.sort(key=lambda x:x[0])
        suffix = ".etymology.txt" if args.etymology else ".txt"
        with open(os.path.join(args.output_dir, f"{lang}{suffix}"), "w", encoding="utf-8") as f:
            for i, (_, (title, text)) in enumerate(ld):
                if i > 0: f.write("\n")
                f.write(f"<!-- <title>{title}</title> -->\n\n{text}\n")

def main(argv):
    run(build_parser().parse_args(argv))

if __name__ == "__main__":
    main(sys.argv[1:])
