"""List the pages of one language whose Etymology sections cite a term (English Wiktionary): which French
words come from Latin cor, which English words from Ancient Greek καρδία, and so on. This is the reverse of
following an entry's etymology, which page lookups alone cannot do. Without a term, every entry citing
any term of the source language is listed (which Albanian words come from Proto-Indo-European).
With -c, calques and semantic loans count too (which Greek words calque a French term)."""
import argparse, sys

HELP = "list one language's entries whose etymology cites a term (English Wiktionary)"


def build_parser(add_help=True):
    parser = argparse.ArgumentParser(
        prog="mediawiki-tools wikt-cites", description=HELP, add_help=add_help,
        epilog="examples: wikt-cites French la cor / wikt-cites -v Russian sla-pro '*sьrdьce' / "
               "wikt-cites -l English grc καρδία / wikt-cites Albanian ine-pro (every entry citing it) / "
               "wikt-cites -c Greek fr (every entry calquing a French term)")
    parser.add_argument("target", metavar="LANGUAGE",
                        help="language whose etymologies are searched, as a heading (French) or code (fr). "
                             "Its Etymology sections are cached per dump; the first use builds them (minutes)")
    parser.add_argument("lang", metavar="SOURCE", help="language of the cited term, code or canonical name; "
                        "its etymology-only varieties count too (la: la-vul, la-med, ...)")
    parser.add_argument("terms", nargs="*", metavar="TERM",
                        help="cited term (compared without diacritics, case, leading * and edge hyphens); "
                             "without terms, every entry citing a term of SOURCE")
    parser.epilog += (" / output: TITLE, the citing template (without terms: the cited terms), and the "
                      "relation of the whole etymology to SOURCE (inherited, borrowed, derived: {{der}} only; "
                      "with -c also calque, semantic loan, phono-semantic matching; or -)")
    parser.add_argument("-l", "--links", action="store_true",
                        help="also count mentions ({{m}}, {{l}}, {{cog}}), not only inh/der/bor templates")
    parser.add_argument("-c", "--calque", action="store_true",
                        help="also count calques ({{calque}}, {{cal}}, {{clq}}, {{pcal}}), semantic loans ({{sl}}) and "
                             "phono-semantic matchings ({{psm}}), not only inh/der/bor templates")
    parser.add_argument("-v", "--verbose", action="store_true", help="print each etymology section too")
    parser.add_argument("-w", "--wiki", default="enwiktionary", help="wiki of the DB (default: enwiktionary)")
    return parser


def run(args):
    from .paths import open_db
    from .wiktionary import Languages, ReverseIndex, etymology_pages, relation
    from .wiktionary import templates as T
    from .wikt_entry import code_of
    langs = Languages(open_db(args.wiki))
    src = code_of(langs, args.lang)
    if src is None: sys.exit(f"unknown language: {args.lang}")
    target = langs.name(args.target) or args.target
    tcode = code_of(langs, target)
    pages = etymology_pages(target, args.wiki)
    codes = langs.varieties(src)
    families = T.SOURCE | T.CALQUE if args.calque else T.SOURCE
    if not args.terms:
        links = {"m", "l", "cog"} if args.links else ()
        for title, text in pages.items():
            terms = list(dict.fromkeys(t.strip() for _, c, t in
                                       T.sources(text, None if args.links else tcode, links, families)
                                       if c in codes and t.strip() not in ("", "-")))
            if not terms: continue
            print(f"{title}\t{' / '.join(terms)}\t{relation(text, tcode, codes, families=families) or '-'}")
            if args.verbose: print(text.strip() + "\n")
        return
    idx = ReverseIndex(pages, None if args.links else tcode, {"m", "l", "cog"} if args.links else (), families)
    for term in args.terms:
        if len(args.terms) > 1: print(f"# {term}")
        for title, name in idx.get(term, codes).items():
            print(f"{title}\t{name}\t"
                  f"{relation(pages[title], tcode, codes, term=term, families=families) or '-'}")
            if args.verbose: print(pages[title].strip() + "\n")


def main(argv):
    run(build_parser().parse_args(argv))


if __name__ == "__main__":
    main(sys.argv[1:])
