"""Check which terms a reconstruction reaches through its descendant lists (English Wiktionary): does
Proto-Indo-European *ḱḗr reach Ancient Greek καρδία and Latin cor? The descendant lists are followed
breadth-first ({{desc}}/{{desctree}}, and reconstructed terms on `*` lines, in the Descendants and
Derived terms sections) with `Resolver.reach_paths`. Cognates named in etymologies are not followed,
so a term derived from another formation of the same root (*ǵn̥h₃sḱéti, not *ǵn̥néh₃ti) is not
reached; check it again from the root. A target with a language only (`la:`) lists the terms of that
language that the lists reach, as candidates to check.

For a term that is not reached, its own etymology is followed back to the root language
(`Resolver.ancestors`), which shows a different reconstruction or a one-way link: an etymology that
cites the root term although the root's lists do not reach the term. A one-way link counts as ✓, since
the two are linked in one direction."""
import argparse, re, sys

HELP = "check whether a reconstruction's descendant lists reach given terms (English Wiktionary)"


def build_parser(add_help=True):
    parser = argparse.ArgumentParser(
        prog="mediawiki-tools wikt-reach", description=HELP, add_help=add_help,
        epilog="examples: wikt-reach ine-pro '*ḱḗr' grc:καρδία la:cor la:cordis got:𐌷𐌰𐌹𐍂𐍄𐍉 / "
               "wikt-reach cel-pro '*kridyom' sga:cride cy:craidd / wikt-reach ine-pro '*wĺ̥kʷos' la: grc: "
               "(every Latin and Greek term reached) / output: ✓ or ✗, LANG, TERM and a note: "
               "the lemma an inflected form was matched by, 'no entry' if the term has no entry, for ✗ "
               "the root-language terms of the term's own etymology, and for a term whose etymology cites the "
               "root but is not reached, ✓ with 'one-way link'; with -v, the entries whose lists led to ✓")
    parser.add_argument("lang", metavar="LANG", help="language of the root, code or canonical name (ine-pro)")
    parser.add_argument("term", metavar="TERM", help="root term (a leading * is optional)")
    parser.add_argument("targets", nargs="+", metavar="LANG:TERM",
                        help="terms to check, with a language code or canonical name (grc:καρδία); "
                             "compared without diacritics and case. LANG: alone lists the terms of LANG reached")
    parser.add_argument("-d", "--depth", type=int, default=6, help="levels of descendant lists to follow (default: 6)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="show the path of entries whose descendant lists led to each ✓ term")
    parser.add_argument("-w", "--wiki", default="enwiktionary", help="wiki of the DB (default: enwiktionary)")
    return parser


def check(r, code, term, targets, depth=6, verbose=False):
    """Yield (mark, code, term, note) for (code, term) targets; see the module docstring."""
    from .wiktionary import affix_key, norm
    forms = r.reach_forms(code, term, depth)
    reached = {k: path for k, (_, path) in forms.items()}

    def via(key, notes):
        if verbose: notes.append("path: " + " > ".join(f"{c} {t}" for c, t in reached[key]))
        return "; ".join(notes)

    for c, t in targets:
        if not t.strip():  # LANG: alone: the terms of LANG reached
            for (cc, _), (tt, path) in forms.items():
                if cc == c: yield "✓", c, tt, via((cc, affix_key(tt)), [] if r.get(c, tt)[1] else ["no entry"])
            continue
        title, text = r.get(c, t)
        if (c, affix_key(t)) in reached:
            yield "✓", c, t, via((c, affix_key(t)), [] if text else ["no entry"])
            continue
        if text is None:
            yield "✗", c, t, "no entry"
            continue
        lt, _ = r.lemma(c, title, text, always=True)
        if lt != title and (c, affix_key(lt)) in reached:
            yield "✓", c, t, via((c, affix_key(lt)), [f"lemma {lt}"])
            continue
        lt, ltext = r.lemma(c, title, text)
        roots = list(dict.fromkeys(re.sub(r"<[^<>]*(?:<[^<>]*>[^<>]*)*>", "", x)
                                   for cc, x in r.ancestors(c, ltext, target=code) if cc == code))
        note = "etymology: " + " / ".join(roots) if roots else "etymology: no " + code
        if any(norm(x) == norm(term) for x in roots):
            yield "✓", c, t, note + " (one-way link)"
        else:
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
    for mark, c, t, note in check(r, code, args.term, targets, args.depth, args.verbose):
        print(f"{mark}\t{c}\t{t}" + (f"\t{note}" if note else ""))


def main(argv):
    run(build_parser().parse_args(argv))


if __name__ == "__main__":
    main(sys.argv[1:])
