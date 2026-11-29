"""Check which terms a reconstruction reaches through its descendant lists (English Wiktionary): does
Proto-Indo-European *ḱḗr reach Ancient Greek καρδία and Latin cor? The descendant lists are followed
breadth-first ({{desc}}/{{desctree}}, and reconstructed terms on `*` lines) with `Resolver.reach`.

For a term that is not reached, its own etymology is followed back to the root language
(`Resolver.ancestors`), which shows a different reconstruction or a one-way link."""
import argparse, sys

HELP = "check whether a reconstruction's descendant lists reach given terms (English Wiktionary)"


def build_parser(add_help=True):
    parser = argparse.ArgumentParser(
        prog="mediawiki-tools wikt-reach", description=HELP, add_help=add_help,
        epilog="examples: wikt-reach ine-pro '*ḱḗr' grc:καρδία la:cor la:cordis got:𐌷𐌰𐌹𐍂𐍄𐍉 / "
               "wikt-reach cel-pro '*kridyom' sga:cride cy:craidd / output: ✓ or ✗, LANG, TERM and a note: "
               "the lemma an inflected form was matched by, or for ✗ the root-language terms of the "
               "term's own etymology ('no entry' if the term has no entry)")
    parser.add_argument("lang", metavar="LANG", help="language of the root, code or canonical name (ine-pro)")
    parser.add_argument("term", metavar="TERM", help="root term (a leading * is optional)")
    parser.add_argument("targets", nargs="+", metavar="LANG:TERM",
                        help="terms to check, with a language code or canonical name (grc:καρδία); "
                             "compared without diacritics and case")
    parser.add_argument("-d", "--depth", type=int, default=6, help="levels of descendant lists to follow (default: 6)")
    parser.add_argument("-w", "--wiki", default="enwiktionary", help="wiki of the DB (default: enwiktionary)")
    return parser


def check(r, code, term, targets, depth=6):
    """Yield (mark, code, term, note) for (code, term) targets; see the module docstring."""
    from .wiktionary import norm
    reached = r.reach(code, term, depth)
    for c, t in targets:
        if (c, norm(t)) in reached:
            yield "✓", c, t, ""
            continue
        title, text = r.get(c, t)
        if text is None:
            yield "✗", c, t, "no entry"
            continue
        lt, ltext = r.lemma(c, title, text)
        if lt != title and (c, norm(lt)) in reached:
            yield "✓", c, t, f"lemma {lt}"
            continue
        roots = [x for cc, x in r.ancestors(c, ltext, target=code) if cc == code]
        note = "etymology: " + " / ".join(roots) if roots else "etymology: no " + code
        if any(norm(x) == norm(term) for x in roots): note += " (one-way link)"
        yield "✗", c, t, note


def run(args):
    from .paths import db_path
    from .wiktionary import Resolver, Wiktionary
    from .wikt_entry import code_of
    r = Resolver(Wiktionary(db_path(args.wiki)))
    code = code_of(r.langs, args.lang)
    if code is None: sys.exit(f"unknown language: {args.lang}")
    if r.get(code, args.term)[1] is None:
        sys.exit(f"not found: {r.langs.title(code, args.term)}")
    targets = []
    for x in args.targets:
        lang, sep, term = x.partition(":")
        c = code_of(r.langs, lang) if sep else None
        if c is None: sys.exit(f"expected LANG:TERM with a known language: {x}")
        targets.append((c, term))
    for mark, c, t, note in check(r, code, args.term, targets, args.depth):
        print(f"{mark}\t{c}\t{t}" + (f"\t{note}" if note else ""))


def main(argv):
    run(build_parser().parse_args(argv))


if __name__ == "__main__":
    main(sys.argv[1:])
