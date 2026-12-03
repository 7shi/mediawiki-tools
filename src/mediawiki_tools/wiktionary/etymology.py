"""Etymology sections, ancestor chains and descendant traversal on the English Wiktionary."""
import re, unicodedata

from . import templates as T
from .langs import Languages
from .page import Wiktionary

HEADING = re.compile(r"^(=+)\s*(.*?)\s*=+\s*$")
BORROWING_FLAG = re.compile(r"(?:^|\|)\s*(?:bor|lbor|slbor)=")
# What `relation()` returns for a calque, tried after inherited, borrowed and derived
CALQUE_KINDS = ("calque", "semantic loan", "phono-semantic matching")


def norm(s):
    """Comparison key for terms: no diacritics, lowercase, no leading `*`, no edge hyphens, no `·`."""
    s = unicodedata.normalize("NFD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower().strip().lstrip("*").strip("-").replace("·", "")


def affix_key(s):
    """`norm(s)` keeping edge hyphens, so that affixes stay apart from words: "-son" -> "-son", "son" -> "son"."""
    t, key = s.strip().lstrip("*"), norm(s)
    return key and ("-" if t.startswith("-") else "") + key + ("-" if t.endswith("-") else "")


def strip_marks(s, marks):
    """`s` without the combining marks in `marks` (e.g. "\u0304" for macrons): "ā" -> "a"."""
    return unicodedata.normalize("NFC", "".join(c for c in unicodedata.normalize("NFD", s) if c not in marks))


def etym_sections(text):
    """Bodies of the Etymology (N) sections of a language section, subsections included."""
    secs, cur = [], None
    for line in text.split("\n"):
        m = HEADING.match(line)
        if m and m[2].startswith("Etymology"):
            cur = []; secs.append(cur); continue
        if m and len(m[1]) <= 2: cur = None  # language heading
        if cur is not None: cur.append(line)
    return ["\n".join(x) for x in secs]


def etym_text(text):
    """Text of the Etymology subsections only (other subsections dropped)."""
    out, on = [], False
    for line in text.split("\n"):
        m = HEADING.match(line)
        if m: on = m[2].startswith("Etymology")
        elif on: out.append(line)
    return "\n".join(out)


def extract_etymology(text):
    """Etymology headings and bodies of a language section (as written by collect-lang), or ""."""
    keep, on = [], False
    for line in text.split("\n"):
        h = HEADING.match(line)
        if h:
            on = h[2].startswith("Etymology")
            if on: keep.append(line)
            continue
        if on: keep.append(line)
    return "\n".join(keep).strip()


def cognates(text, codes, names=("cog", "cognate")):
    """{code: [term, ...]} of the cognate templates ({{cog|en|heart}}) in the Etymology subsections of
    `text` whose language is in `codes`, in order of appearance without duplicates."""
    out = {c: [] for c in codes}
    for name, args in T.flat(etym_text(text)):
        p = T.positional(args)
        if name.strip() in names and len(p) >= 2 and p[0] in out and p[1] not in out[p[0]]:
            out[p[0]].append(p[1])
    return out


def relation(text, child, parents, via=(), term=None, families=T.SOURCE):
    """How an entry of the `child` language relates to the `parents` languages, from its etymology:
    "inherited", "borrowed", "derived" (only {{der}}, which Wiktionary leaves undecided) or None (not cited).
    With `families` (the etymology templates read, `templates.SOURCE` by default) including `templates.CALQUE`,
    a calque of a parent's term gives "calque", "semantic loan" or "phono-semantic matching" instead.

    `parents` is a set of codes, usually `Languages.varieties(code)` (la: la-vul, la-med, ...). Inherited
    means an {{inh}} of `child` from a parent: Wiktionary writes each inherited stage
    (`{{inh|fr|fro|cuer}}, from {{inh|fr|la|cor}}`). Borrowed means {{bor}}, {{lbor}} and the like from a parent.
    {{ety}} / {{etymon}} are read too. With several etymologies, the one citing `term` from a parent
    (compared with `norm`) is used, or else the first one citing a parent.

    Specializations: `via` lists intermediate languages whose {{inh}} counts as inheritance from the parent
    when the parent is cited at all (for entries that stop the {{inh}} chain at the intermediate stage)."""
    secs = etym_sections(text) or [text]
    key = norm(term) if term else None

    def links(sec):
        out = [(T.kind(n) or ("derived" if n.strip() in ("der", "der+") else ""), c, t)
               for n, c, t in T.sources(sec, child, families=families)]
        for mode, c, t in T.etymons(sec, child):
            k = "inherited" if mode in ("inh", "inh+") else "derived" if mode in ("der", "uder") else T.kind(mode) or ""
            if k in ("inherited", "borrowed", "derived") and not families & T.SOURCE: continue  # as for templates
            out.append((k, c, t))
        return out

    cited = [ls for ls in map(links, secs) if any(c in parents for _, c, _ in ls)]
    if not cited: return None
    ls = next((x for x in cited if key and any(c in parents and norm(t) == key for _, c, t in x)), cited[0])
    if any(k == "inherited" and (c in parents or c in via) for k, c, _ in ls): return "inherited"
    for k in ("borrowed", "derived"):
        if any(kk == k and c in parents for kk, c, _ in ls): return k
    if families & T.CALQUE:  # a template, or the mode of {{etymon}}: {{etymon|el|:sl|fr:influence}}
        for k in CALQUE_KINDS:
            if any(kk == k and c in parents for kk, c, _ in ls): return k
    return None


def etymology_pages(language, wiki="enwiktionary", build=True):
    """{title: etymology sections} of the `language` sections of a wiki, as written by
    `collect-lang --etymology`. The file is cached per dump in `paths.cache_dir(wiki)` and built
    on first use (a few minutes for the English Wiktionary) unless `build` is False."""
    from .. import collect_lang, paths
    path = paths.cache_dir(wiki) / f"{language}.etymology.txt"
    if not path.exists():
        if not build: raise FileNotFoundError(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        collect_lang.run(collect_lang.build_parser().parse_args(
            [str(paths.db_path(wiki)), language, "--etymology", "-o", str(path.parent)]))
    return collect_lang.read(path)


class ReverseIndex:
    """Reverse index of etymology sections: source term -> the pages whose etymology cites it.

    `pages` is {title: text} (e.g. from `etymology_pages`). The source terms are those of
    `templates.sources(text, lang, links, families)` (inh/der/bor; add `templates.CALQUE` for calques);
    results keep the order of `pages`.
    """

    def __init__(self, pages, lang=None, links=(), families=T.SOURCE):
        self.terms = {}
        for title, text in pages.items():
            for name, code, term in T.sources(text, lang, links, families):
                if (key := norm(term)):  # "-" and the like carry no term
                    self.terms.setdefault(key, []).append((title, code, name))

    def get(self, term, codes=None):
        """{title: template name} of the pages citing `term` (compared with `norm`) in one of `codes`
        (any language if None). With several citations in a page, the last template name is kept."""
        out = {}
        for title, code, name in self.terms.get(norm(term), ()) if norm(term) else ():
            if codes is None or code in codes: out[title] = name
        return out


class Resolver:
    """Follows etymology and descendant links between entries.

    `codes` restricts the languages whose entries are fetched (None: all languages).
    Results of `get` are cached.
    """

    # Combining marks tried away when a linked term is not found as written
    # (links often carry macrons/breves or accents that page titles lack).
    STRIP_SECTION = ("̄̆", "̄̆́̀̃")
    STRIP_RECONSTRUCTED = "̀́̂̃̏̑"  # tones/accents (e.g. Proto-Slavic), then also macrons/breves (*gně̄zdò)

    def __init__(self, wikt=None, langs=None, codes=None):
        self.wikt = wikt or Wiktionary()
        self.langs = langs or Languages(self.wikt.db)
        self.codes = codes
        self.cache = {}

    def known(self, code):
        """True if entries of `code` are fetched."""
        return (self.codes is None or code in self.codes) and self.langs.heading(code) is not None

    def is_reconstructed(self, code):
        return self.langs.is_reconstructed(code)

    def get(self, code, term):
        """(title, text) of the entry of a term: the language section, or the whole Reconstruction page.
        Terms of reconstructed languages, and terms with a leading `*` in any language (Vulgar Latin *corem),
        are looked up in the Reconstruction namespace. (None, None) if not found or the language is not known."""
        recon = self.known(code) and self.is_reconstructed(code)
        term = term.strip().lstrip("*") if recon else term.strip()
        term = re.sub(r"\[\[|\]\]", "", term)
        key = (code, term)
        if key not in self.cache:
            t, body = None, None
            if not self.known(code):
                pass
            elif recon:
                prefix = f"Reconstruction:{self.langs.heading(code)}/"
                t, body = self.wikt.lookup(prefix + term, "")
                for marks in (self.STRIP_RECONSTRUCTED, self.STRIP_RECONSTRUCTED + "̄̆"):
                    if body is not None: break
                    t2 = strip_marks(term, marks)
                    if t2 != term: t, body = self.wikt.lookup(prefix + t2, "")
            else:
                heading = self.langs.heading(code)
                if term.startswith("*"):
                    # a reconstructed term of an attested language (Vulgar Latin *corem, Old English *wōþ)
                    # lives at Reconstruction:<language>/<term>, as Wiktionary links it
                    prefix = f"Reconstruction:{heading}/"
                    for t2 in dict.fromkeys([term[1:]] + [strip_marks(term[1:], m) for m in self.STRIP_SECTION]):
                        t, body = self.wikt.lookup(prefix + t2, "")
                        if body: break
                if body is None:
                    t, body = self.wikt.lookup(term, heading)
                if body is None:
                    for marks in self.STRIP_SECTION:
                        t, body = self.wikt.lookup(strip_marks(term, marks), heading)
                        if body: break
            self.cache[key] = (t, body)
        return self.cache[key]

    def lemma(self, code, title, text, depth=0, always=False):
        """Follow form-of templates (inflected forms, alternative spellings) to the lemma
        when the entry has no etymology of its own, or with `always`, even when it has one
        (Russian меня, an inflection of я with an etymology of its own)."""
        if depth < 3 and (always or not etym_text(text).strip()):
            m = T.FORM_OF.search(text)
            if m and m[1] == code:
                t, body = self.get(code, m[2])
                if body: return self.lemma(code, t, body, depth + 1, always)
        return title, text

    def ancestors(self, code, text, depth=0, etym_no=None, target="ine-pro"):
        """Ancestor chain [(code, term), ...] from the inh/der/bor and {{ety}}/{{etymon}} templates of an entry.

        Some entries (e.g. Welsh) give the whole chain in one etymology, so all source templates whose
        first argument is `code` are collected in order. With several etymologies, `etym_no` (1-based)
        selects one; otherwise the first one with such a template is used. If `target` is not reached,
        a {{root}} / {{PIE word}} link to it is used, and then the page of the last ancestor is followed.
        """
        secs = etym_sections(text)
        if etym_no and len(secs) >= etym_no:
            et = etym_text("===Etymology===\n" + secs[etym_no - 1])
        elif len(secs) > 1:
            et = None
            for sec in secs:
                e = etym_text("===Etymology===\n" + sec)
                if any(n.strip() in T.SOURCE | T.ETYMON and [x.strip() for x in a.split("|")][:1] == [code]
                       for n, a in T.flat(e)):
                    et = e; break
            if et is None: et = etym_text("===Etymology===\n" + secs[0])
        else:
            et = etym_text(text)
        chain = []
        for name, args in T.flat(et):
            if name.strip() in T.SOURCE:
                p = [x.strip() for x in args.split("|") if "=" not in x]
                if len(p) >= 3 and p[0] == code:
                    term = p[2] or (p[3] if len(p) > 3 else "")
                    if not term or term == "-": continue
                    for c in (x.strip() for x in p[1].split(",")):  # {{bor|fr|ru,uk|борщ}}
                        if c and (c, term) not in chain: chain.append((c, term))
            elif name.strip() in T.ETYMON:
                # {{etymon|hi|:inh|pra:𑀤𑀁𑀢<id:tooth>}}: the sources are `code:term` arguments
                for _, c, term in T.etymons(f"{{{{{name}|{args}}}}}", code):
                    if term and term != "-" and (c, term) not in chain: chain.append((c, term))
        if not any(c == target for c, _ in chain):
            for name, args in T.flat(et):
                p = [x.strip() for x in args.split("|") if "=" not in x]
                if name.strip() == "root" and len(p) >= 3 and p[1] == target:
                    chain.append((target, p[2])); break
                if target == "ine-pro" and name.strip() == "PIE word" and len(p) >= 2:
                    chain.append((target, "*" + p[1])); break
        if depth < 6 and not any(c == target for c, _ in chain):
            for c, t in reversed(chain):
                _, body = self.get(c, t)
                if body:
                    more = self.ancestors(c, body, depth + 1, target=target)
                    chain += [x for x in more if x not in chain]
                    break
        return chain

    def descendants(self, code, term, target, via=(), depth=0, names=T.DESCENDANT):
        """[(term, borrowed, path)] of the `target`-language terms in the descendant lists of an entry.

        Templates in `names` ({{desc}}/{{desctree}}) are read line by line; `borrowed` is True when
        the template marks a borrowing (bor=/lbor=/slbor=). Entries of the `via` languages listed there
        (e.g. Old French between Latin and French) are followed down to `depth` levels; `path` is the
        tuple of (code, term) entries passed through. Terms are returned as written (links not removed).
        """
        out = []
        _, body = self.get(code, term)
        if not body: return out
        for line in body.split("\n"):
            for name, args in T.flat(line):
                if name.strip() not in names: continue
                p = T.positional(args)
                if len(p) < 2 or not p[1]: continue
                if p[0] == target:
                    out.append((p[1], bool(BORROWING_FLAG.search(args)), ()))
                elif p[0] in via and depth > 0 and self.known(p[0]):
                    out += [(t, b, ((p[0], p[1]),) + path)
                            for t, b, path in self.descendants(p[0], p[1], target, via, depth - 1, names)]
        return out

    # Sections whose lists hold descendants (Derived terms on root pages); links elsewhere
    # (Etymology, Related terms, See also) name cognates and relatives, not descendants.
    DESCENDANT_SECTIONS = ("Descendants", "Derived terms")

    def reach(self, code, term, depth, allowed=None):
        """Set of (code, affix_key(term)) reached from an entry; see `reach_paths`."""
        return set(self.reach_paths(code, term, depth, allowed))

    def reach_paths(self, code, term, depth, allowed=None):
        """{(code, affix_key(term)): path} of the terms linked in the descendant lists of an entry, breadth-first:
        {{desc}}/{{desctree}} (all their terms) and reconstructed terms on `*` lines, in the Descendants and
        Derived terms sections only, down to `depth` levels. `path` is the list of (code, term) entries
        whose lists led to the term, starting with the entry itself. `allowed` restricts the languages
        followed (links of other languages are still collected)."""
        return {k: path for k, (_, path) in self.reach_forms(code, term, depth, allowed).items()}

    def reach_forms(self, code, term, depth, allowed=None):
        """Like `reach_paths`, with values (term as written in the first list that links it, path)."""
        out, seen = {}, {(code, term)}
        frontier = [(code, term, [(code, term)])]
        for d in range(depth + 1):
            nxt = []
            for c0, t0, path in frontier:
                _, body = self.get(c0, t0)
                if not body: continue
                in_list = False
                for line in body.split("\n"):
                    m = HEADING.match(line)
                    if m:
                        in_list = m[2].startswith(self.DESCENDANT_SECTIONS); continue
                    if not in_list: continue
                    desc_line = line.startswith("*")
                    for name, args in T.walk(line):
                        name = name.strip()
                        p = T.positional(args)
                        if name in T.DESCENDANT and len(p) >= 2: c, terms = p[0], p[1:]
                        elif name in T.LINK and len(p) >= 2: c, terms = p[0], p[1:2]
                        elif name in T.SOURCE and len(p) >= 3: c, terms = p[1], p[2:3]
                        else: continue
                        # a list of source languages ({{bor|fr|ru,uk|борщ}}) gives the term for each
                        cs = [x.strip() for x in c.split(",")] if name in T.SOURCE else [c]
                        for c in cs:
                            for tt in (x.strip() for t in terms for x in t.split(",")):
                                if not c or not tt or T.PLACEHOLDER in tt: continue
                                out.setdefault((c, affix_key(tt)), (tt, path))
                                follow = ((name in T.DESCENDANT or (desc_line and self.is_reconstructed(c)))
                                          and self.known(c))
                                if follow and (allowed is None or c in allowed) and (c, tt) not in seen:
                                    seen.add((c, tt)); nxt.append((c, tt, path + [(c, tt)]))
            frontier = nxt
        return out
