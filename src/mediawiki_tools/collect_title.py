import argparse, re, sys
from . import mediawiki

HELP = "collect pages by title regex"

def build_parser(add_help=True):
    parser = argparse.ArgumentParser(
        prog="mediawiki-tools collect-title", description=HELP, add_help=add_help)
    parser.add_argument("db", help="DB file, or a wiki name (enwiktionary) for its DB in the common location")
    parser.add_argument("output")
    parser.add_argument("regex")
    return parser

def run(args):
    pattern = re.compile(args.regex)
    from .paths import resolve_db
    db = mediawiki.DB(resolve_db(args.db))

    pages = []
    count = db.cur.execute("SELECT COUNT(*) FROM pages").fetchone()[0]
    for i, (id, title) in enumerate(db.cur.execute(
            "SELECT id, title FROM pages"), start=1):
        if i == 1 or i % 10000 == 0 or i == count:
            sys.stderr.write(f"\rreading `pages`... {i:,} / {count:,}")
            sys.stderr.flush()
        if pattern.search(title):
            pages.append((title.strip().lower().replace("-", ""), id))
    sys.stderr.write("\n")
    if not pages:
        sys.stderr.write("no pages\n")
        exit(0)

    sys.stderr.write("Sorting...\n")
    pages.sort(key=lambda x:x[0])

    with open(args.output, "w", encoding="utf-8") as f:
        count = len(pages)
        for i, (_, id) in enumerate(pages, start=1):
            if i == 1 or i % 100 == 0 or i == count:
                sys.stderr.write(f"\rwriting `pages`... {i:,} / {count:,}")
                sys.stderr.flush()
            page = db[id]
            text = page.text.strip()
            if i > 1: f.write("\n")
            f.write(f"<!-- <title>{page.title}</title> -->\n\n{text}\n")
    sys.stderr.write("\n")

def main(argv):
    run(build_parser().parse_args(argv))

if __name__ == "__main__":
    main(sys.argv[1:])
