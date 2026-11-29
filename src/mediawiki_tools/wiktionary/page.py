"""Fetching enwiktionary pages and cutting out language sections."""
import re

from ..mediawiki import DB
from ..paths import db_path

HEADING = re.compile(r"^(=+)\s*(.*?)\s*=+\s*$")
H2 = re.compile(r"^==\s*([^=].*?)\s*==\s*$")
REDIRECT = re.compile(r"#REDIRECT\s*\[\[(.*?)(#.*)?\]\]", re.I)


def section(text, name):
    """The level-2 section `==name==` of a page (heading line included), or None if absent."""
    out, on = [], False
    for line in text.split("\n"):
        m = H2.match(line)
        if m: on = (m[1] == name)
        if on: out.append(line)
    return "\n".join(out).strip() + "\n" if out else None


def subsections(text, pattern):
    """[(heading, body)] of the sections of any level whose heading matches the regular expression
    `pattern` (`re.search`), e.g. `"Derived terms|Related terms"`. A body runs to the next heading."""
    out, cur = [], None
    for line in text.split("\n"):
        m = HEADING.match(line)
        if m:
            cur = None
            if re.search(pattern, m[2]):
                cur = []; out.append((m[2], cur))
        elif cur is not None:
            cur.append(line)
    return [(h, "\n".join(b)) for h, b in out]


class Wiktionary:
    """Page access to an enwiktionary DB (by default the shared one, see mediawiki_tools.paths)."""

    def __init__(self, db=None):
        if db is None: db = db_path("enwiktionary")
        self.db = db if isinstance(db, DB) else DB(str(db))

    def page(self, title, max_redirects=3):
        """(resolved title, wikitext) following up to `max_redirects` redirects, or (None, None)."""
        for _ in range(max_redirects):
            try: p = self.db[title]
            except Exception: return None, None
            if p is None or p.text is None: return None, None
            m = REDIRECT.match(p.text)
            if not m: return title, p.text
            title = m[1]
        return None, None

    def lookup(self, title, heading):
        """(resolved title, text) of the `heading` section of a page.
        Reconstruction pages hold a single language, so the whole page is returned."""
        t, text = self.page(title)
        if text is None: return None, None
        if t.startswith("Reconstruction:"): return t, text.strip() + "\n"
        sec = section(text, heading)
        return (t, sec) if sec else (None, None)
