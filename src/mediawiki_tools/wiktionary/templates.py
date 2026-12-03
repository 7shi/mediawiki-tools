"""Template parsing for enwiktionary wikitext.

Two levels are provided:

- `flat(text)`: innermost templates only (no `{{` or `}}` inside), as (name, argument string) pairs.
  This is fast and enough for most etymology and descendant templates.
- `walk(text)`: every template with arguments, inner ones first and then the ones around them,
  whose argument strings have the inner templates replaced by `PLACEHOLDER`.
- `parse(text)`: top-level templates with nesting, as `Template` objects whose arguments
  are split without breaking at `|` inside nested templates or links.
"""
import re
from dataclasses import dataclass, field

from ..mediawiki_parse import split_toplevel

FLAT = re.compile(r"\{\{([^{}|]+)\|([^{}]*)\}\}")

# Templates whose 2nd/3rd arguments are a source language and term: {{inh|en|enm|term}}
SOURCE = {"inh", "inh+", "der", "der+", "bor", "bor+", "lbor", "slbor", "obor", "ubor", "learned borrowing"}
INHERITED = {"inh", "inh+"}
BORROWED = {"bor", "bor+", "lbor", "slbor", "obor", "ubor", "learned borrowing"}
# Calques, with the same arguments: {{calque|el|fr|télévision}} ({{cal}}, {{clq}}), a partial calque {{pcal}},
# a semantic loan {{sl|el|fr|influence}} (a new sense of an existing word), phono-semantic matching {{psm}}
CALQUE = {"cal", "calque", "clq", "pcal", "partial calque", "sl", "semantic loan", "psm", "phono-semantic matching"}
SEMANTIC_LOAN = {"sl", "semantic loan"}
PSM = {"psm", "phono-semantic matching"}
# Templates whose 1st/2nd arguments are a language and term: {{m|la|term}}
LINK = {"cog", "cognate", "m", "l", "ll", "desc", "desctree", "noncog", "m+", "l-self", "mention", "link", "affix", "root"}
DESCENDANT = {"desc", "desctree"}
# Form-of templates: {{plural of|en|term}} -> (code, lemma)
FORM_OF = re.compile(r"\{\{(?:alt sp|alt form|alternative form of|alternative spelling of|inflection of|infl of|"
                     r"plural of|genitive of|form of|verbal noun of|alt sp of|superseded spelling of|"
                     r"obsolete spelling of|lenition of|eclipsis of|soft mutation of|nasal mutation of|"
                     r"aspirate mutation of|h-prothesis of)\|([^|{}]+)\|([^|{}]+)")


COMMENT = re.compile(r"<!--.*?(?:-->|$)", re.S)


def uncomment(text):
    """Text without HTML comments, which may sit inside template arguments ({{bor|sq|vec|ruga<!--||id-->}});
    an unclosed comment runs to the end, as in MediaWiki."""
    return COMMENT.sub("", text) if "<!--" in text else text


def flat(text):
    """[(name, argument string)] of the innermost templates that have arguments (HTML comments removed)."""
    return FLAT.findall(uncomment(text))


PLACEHOLDER = "\x00"
BARE = re.compile(r"\{\{[^{}|]*\}\}")


def walk(text):
    """[(name, argument string)] of all templates with arguments, nested ones included: inner templates
    come first and are replaced by `PLACEHOLDER` in the arguments of the ones around them
    ({{desc|en|quick|qq={{m|en|wick}}}} -> ("m", "en|wick"), ("desc", "en|quick|qq=\\x00"))."""
    out, text = [], uncomment(text)
    while "{{" in text:
        found = FLAT.findall(text)
        new = BARE.sub(PLACEHOLDER, FLAT.sub(PLACEHOLDER, text))
        out += found
        if new == text: break
        text = new
    return out


def positional(argstr):
    """Positional arguments of an argument string (named `k=v` ones dropped, URLs kept)."""
    ps = [p for p in argstr.split("|") if "=" not in p or p.startswith("http")]
    return [p.strip() for p in ps]


def split_args(argstr):
    """(positional, named) arguments of an argument string without nested templates."""
    pos, kw = [], {}
    for x in argstr.split("|"):
        if "=" in x and re.match(r"^\w+=", x.strip()):
            k, v = x.split("=", 1); kw[k.strip()] = v.strip()
        else:
            pos.append(x.strip())
    return pos, kw


def strip_links(s):
    """`s` without the `[[` `]]` of wiki links: "[[nuit]]" -> "nuit" (piped links are kept as is)."""
    return re.sub(r"\[\[|\]\]", "", s)


def strip_nested(s):
    """Remove all (nested) templates from s."""
    while True:
        t = re.sub(r"\{\{[^{}]*\}\}", "", s)
        if t == s: return s
        s = t


def source(name, argstr, code=None, links=(), families=SOURCE):
    """(template name, source code, source term) if this is an etymology template of `code` in one of the
    template families `families` (`SOURCE` by default, `CALQUE` for calques; any language if None), or a
    template in `links` ({{m|la|term}}: its 1st/2nd arguments); else None. The term of an etymology template
    falls back to the display argument when empty: {{der|en|la||alt}}. The source language is as written,
    so a list of languages stays whole ({{sl|el|fr,en|projection}}; `sources()` splits it)."""
    name = name.strip()
    if name in families:
        p = [x.strip() for x in argstr.split("|") if "=" not in x]
        if len(p) >= 3 and (code is None or p[0] == code):
            t = p[2] or (p[3] if len(p) > 3 else "")
            if t: return name, p[1], t
    elif name in links:
        p = [x.strip() for x in argstr.split("|") if "=" not in x]
        if len(p) >= 2 and p[1]: return name, p[0], p[1]
    return None


def sources(text, code=None, links=(), families=SOURCE):
    """[(template name, source code, source term)] of the etymology templates of `code` in text (any language
    if None) in the template families `families` (see `source`), plus the templates named in `links`.
    A list of source languages gives one entry per language."""
    out = []
    for n, a in flat(text):
        if (s := source(n, a, code, links, families)):
            name, langs, t = s
            out += [(name, c.strip(), t) for c in langs.split(",")]
    return out


ETYMON = {"ety", "etymon"}


def etymons(text, code=None):
    """[(mode, source code, source term)] of the {{ety}} / {{etymon}} templates of `code` in text (any language
    if None): {{ety|fr|:bor|la-med:cordiālis}} -> ("bor", "la-med", "cordiālis"). A `:mode` argument applies to
    the `code:term` arguments after it; inline modifiers (`<id:...>`, `<t:...>`) are dropped."""
    out = []
    for t in parse(text, recursive=True):
        if t.name not in ETYMON or (code is not None and t.arg(1) != code): continue
        mode = ""
        for a in t.positional[1:]:
            if a.strip().startswith(":"): mode = _modifiers(a)[0].strip()[1:].strip()
            elif ":" in _modifiers(a)[0]: _etymon_source(a, mode, out)
    return out


def _modifiers(a):
    """("code:term", [modifier, ...]) of an {{etymon}} argument; modifiers may nest (<ety:inh<x:y>>)."""
    head, mods, depth, cur = "", [], 0, ""
    for ch in a:
        if ch == "<":
            if depth: cur += ch
            depth += 1
        elif ch == ">" and depth:
            depth -= 1
            if depth: cur += ch
            else: mods.append(cur); cur = ""
        elif depth: cur += ch
        else: head += ch
    return head, mods


def _etymon_source(a, mode, out):
    """Append (mode, code, term) of `code:term<mods>` and of the sources nested in its <ety:MODE<...>> modifiers."""
    head, mods = _modifiers(a)
    c, term = head.split(":", 1)
    out.append((mode, c.strip(), term.strip()))
    for m in mods:
        if not m.startswith("ety:"): continue
        inner_mode, inner = _modifiers(m[4:])
        for x in inner:
            if ":" in _modifiers(x)[0]: _etymon_source(x, inner_mode.strip(), out)


def kind(name):
    """"inherited", "borrowed", "calque", "semantic loan" or "phono-semantic matching" for an etymology
    template name, else None."""
    name = name.strip()
    if name in INHERITED: return "inherited"
    if name in BORROWED: return "borrowed"
    if name in SEMANTIC_LOAN: return "semantic loan"
    if name in PSM: return "phono-semantic matching"
    return "calque" if name in CALQUE else None


@dataclass
class Template:
    name: str
    positional: list = field(default_factory=list)
    named: dict = field(default_factory=dict)
    raw: str = ""

    def arg(self, i, default=""):
        """1-based positional argument, like {{{1}}}."""
        return self.positional[i - 1] if 0 < i <= len(self.positional) else default


def _spans(text):
    """(start, end) of each top-level {{...}} in text (balanced braces)."""
    i, n = 0, len(text)
    while (i := text.find("{{", i)) >= 0:
        depth, j = 0, i
        while j < n:
            if text.startswith("{{", j): depth += 1; j += 2
            elif text.startswith("}}", j):
                depth -= 1; j += 2
                if depth == 0: break
            else: j += 1
        if depth: return  # unbalanced: stop
        yield i, j
        i = j


def parse_one(raw):
    """Parse one `{{name|...}}` string into a Template."""
    parts = split_toplevel(raw[2:-2])
    t = Template(parts[0].strip(), raw=raw)
    for p in parts[1:]:
        k, eq, v = p.partition("=")
        if eq and re.fullmatch(r"\s*[\w -]+\s*", k) and "{{" not in k and "[[" not in k:
            t.named[k.strip()] = v.strip()
        else:
            t.positional.append(p.strip())
    return t


def parse(text, recursive=False):
    """Top-level templates of text (nesting allowed) as Template objects, in order.
    With recursive=True, templates nested in arguments follow their parent. HTML comments are removed."""
    out, text = [], uncomment(text)
    for i, j in _spans(text):
        t = parse_one(text[i:j])
        out.append(t)
        if recursive:
            out += parse(text[i + 2:j - 2], True)
    return out
