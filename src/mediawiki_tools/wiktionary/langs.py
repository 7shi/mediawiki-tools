"""Language codes of the English Wiktionary, read from its Lua data modules in the DB.

- Module:languages/code to canonical name, Module:etymology languages/code to canonical name:
  code -> canonical name
- Module:languages/data/exceptional: `type = "reconstructed"`
- Module:etymology languages/data: the parent of each etymology-only language (e.g. xtg -> cel-gau)

Terms of an etymology-only language (Transalpine Gaulish, Vulgar Latin, ...) are entered under
the heading of the full language it belongs to, so `heading()` follows the parent chain.
"""
import re

CANONICAL = ["Module:languages/code to canonical name", "Module:etymology languages/code to canonical name"]
EXCEPTIONAL = "Module:languages/data/exceptional"
ETYMOLOGY_DATA = "Module:etymology languages/data"

FLAT_ENTRY = re.compile(r'^\s*\["([^"]+)"\]\s*=\s*"((?:[^"\\]|\\.)*)"', re.M)
DATA_ENTRY = re.compile(r'^m\["([^"]+)"\]\s*=\s*\{(.*?)^\}', re.M | re.S)


class Languages:
    """Code/name lookups. `extra` adds or overrides code -> name (e.g. codes since retired)."""

    def __init__(self, db, extra=None):
        self.db = db  # mediawiki_tools.mediawiki.DB
        self.names = {}
        for title in CANONICAL:
            self.names.update(FLAT_ENTRY.findall(self._text(title)))
        self.names.update(extra or {})
        self._reconstructed = None
        self._parents = None

    def _text(self, title):
        p = self.db[title]
        return p.text if p is not None and p.text else ""

    def _load_data(self):
        self._reconstructed, self._parents = set(), {}
        for code, body in DATA_ENTRY.findall(self._text(EXCEPTIONAL)):
            if re.search(r'\btype\s*=\s*"[^"]*\breconstructed\b', body):
                self._reconstructed.add(code)
        for code, body in DATA_ENTRY.findall(self._text(ETYMOLOGY_DATA)):
            # positional fields: canonical name, Wikidata id (a number), parent code
            pos = re.findall(r'^\t("(?:[^"\\]|\\.)*"|\d+|nil),', body, re.M)
            if len(pos) >= 3 and pos[2].startswith('"'):
                self._parents[code] = pos[2].strip('"')

    def name(self, code):
        """Canonical name, or None for an unknown code."""
        return self.names.get(code)

    def code(self, name):
        """Code of a canonical name (the first one found), or None."""
        for c, n in self.names.items():
            if n == name: return c
        return None

    def parent(self, code):
        """Parent of an etymology-only language, or None for a full language."""
        if self._parents is None: self._load_data()
        return self._parents.get(code)

    def entry_code(self, code):
        """The full language whose entries hold terms of `code`."""
        seen = set()
        while (p := self.parent(code)) and code not in seen:
            seen.add(code); code = p
        return code

    def varieties(self, code):
        """`code` and the etymology-only languages under it, at any depth
        (la -> la-cla, la-vul, la-lat, la-med, la-new, itc-ola, ...)."""
        if self._parents is None: self._load_data()
        out = {code}
        while True:
            more = {c for c, p in self._parents.items() if p in out} - out
            if not more: return out
            out |= more

    def heading(self, code):
        """The level-2 heading (or Reconstruction: name) under which terms of `code` are entered."""
        return self.name(self.entry_code(code))

    def is_reconstructed(self, code):
        """True if terms of `code` live in the Reconstruction namespace.
        Besides `type = "reconstructed"`, codes ending in -pro count (Proto-Brythonic, Proto-Norse, ...)."""
        if self._reconstructed is None: self._load_data()
        code = self.entry_code(code)
        return code in self._reconstructed or code.endswith("-pro")

    def title(self, code, term):
        """Page title for a term: `Reconstruction:<name>/<term>` for reconstructed languages and for terms
        with a leading `*` (reconstructed terms of attested languages, such as Vulgar Latin *corem)."""
        if self.is_reconstructed(code) or term.startswith("*"):
            return f"Reconstruction:{self.heading(code)}/{term.lstrip('*')}"
        return term
