"""Print the entry of a term in one language on the English Wiktionary: only that language's section
of the page, or the whole page for a reconstructed language (Reconstruction:<language>/<term>)."""
import argparse, sys

HELP = "print one language's entry of a term (English Wiktionary)"


def build_parser(add_help=True):
    parser = argparse.ArgumentParser(
        prog="mediawiki-tools wikt-entry", description=HELP, add_help=add_help,
        epilog="examples: wikt-entry la cor / wikt-entry Latin cōr / wikt-entry ine-pro '*ḱḗr' / "
               "wikt-entry -s Descendants sla-pro '*sьrdьce' / wikt-entry -e sga cride")
    parser.add_argument("lang", metavar="LANG", help="language code (la, ine-pro, xtg, ...) or canonical name (Latin)")
    parser.add_argument("terms", nargs="+", metavar="TERM",
                        help="term as linked (marks such as macrons missing from titles are tried away; "
                             "a leading * is optional for reconstructed languages)")
    g = parser.add_mutually_exclusive_group()
    g.add_argument("-e", "--etymology", action="store_true", help="only the Etymology sections")
    g.add_argument("-s", "--section", metavar="REGEX",
                   help="only the subsections whose heading matches REGEX (Descendants, Pronunciation, ...)")
    parser.add_argument("-w", "--wiki", default="enwiktionary", help="wiki of the DB (default: enwiktionary)")
    return parser


def code_of(langs, lang):
    """A language code from a code or a canonical name, or None."""
    return lang if langs.name(lang) else langs.code(lang)


def run(args):
    from .paths import db_path
    from .wiktionary import Resolver, Wiktionary, etym_text, subsections
    r = Resolver(Wiktionary(db_path(args.wiki)))
    code = code_of(r.langs, args.lang)
    if code is None: sys.exit(f"unknown language: {args.lang}")
    status = 0
    for term in args.terms:
        title, text = r.get(code, term)
        if text is None:
            print(f"<!-- not found: {r.langs.title(code, term)} ({r.langs.heading(code)}) -->")
            status = 1
            continue
        if args.etymology:
            text = etym_text(text).strip() + "\n"
        elif args.section:
            text = "".join(f"===={h}====\n{b.strip()}\n\n" for h, b in subsections(text, args.section))
        print(f"<!-- {title} -->\n{text}")
    sys.exit(status)


def main(argv):
    run(build_parser().parse_args(argv))


if __name__ == "__main__":
    main(sys.argv[1:])
