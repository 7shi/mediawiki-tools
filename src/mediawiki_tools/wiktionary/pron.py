"""Pronunciations ({{IPA}}) in English Wiktionary entries.

- `ipa_templates(text, code)`: the {{IPA|code|...}} templates of a text as (transcriptions, accent) pairs
- `select_ipa(entries, prefer, plain)`: choose one transcription by accent (dialect) qualifier
- `pron_scopes(text, etym_no)`: where to look for the pronunciation of one etymology of an entry
"""
import re

from .templates import parse, strip_nested

ETYMOLOGY = re.compile(r"^===Etymology(?: (\d+))?===\s*$", re.M)


def ipa_templates(text, code, phonetic=False):
    """[(transcriptions, accent)] of the {{IPA|code|...}} templates in text, in order. Transcriptions are
    the phonemic ones (`/.../`), or with `phonetic` also the phonetic ones (`[...]`); templates without
    any are skipped. `accent` is the `a=` qualifier ("" if none). Nested templates in arguments are removed."""
    marks = ("/", "[") if phonetic else ("/",)
    out = []
    for t in parse(text, recursive=True):
        if t.name != "IPA" or t.arg(1) != code: continue
        prons = [p for p in (strip_nested(x).strip() for x in t.positional[1:]) if p.startswith(marks)]
        if prons: out.append((prons, strip_nested(t.named.get("a", "")).strip()))
    return out


def select_ipa(entries, prefer=(), plain=("",), fallback=True):
    """The first transcription of the entry (from `ipa_templates`) chosen by its accent qualifier.

    `prefer` is tried in order; an item is a substring of the qualifier ("Galway") or a tuple of
    alternatives at the same rank (("cy-N", "North")). Next come entries whose qualifier is one of `plain`
    (no qualifier by default), then the first entry if `fallback`. None if nothing is chosen."""
    for key in prefer:
        keys = (key,) if isinstance(key, str) else key
        for prons, a in entries:
            if any(k in a for k in keys): return prons[0]
    for prons, a in entries:
        if a in plain: return prons[0]
    return entries[0][0][0] if fallback and entries else None


def pron_scopes(text, etym_no=None):
    """Texts in which to look for the pronunciation of one etymology of a language section, in order.

    Without `===Etymology N===` headings: [text]. Otherwise the selected etymology (`etym_no`, 1-based;
    the first one by default or if absent), then the part before the first etymology (a Pronunciation
    section shared by all), then the whole text."""
    parts = ETYMOLOGY.split(text)
    if len(parts) == 1: return [text]
    pre, secs = parts[0], {}
    for i in range(1, len(parts), 2):
        secs[int(parts[i] or 1)] = parts[i + 1]
    first = secs.get(etym_no or 1) or next(iter(secs.values()))
    return [first, pre, text]
