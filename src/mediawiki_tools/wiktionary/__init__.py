"""Helpers for the English Wiktionary (en.wiktionary.org).

- page: fetching pages (following redirects) and cutting out a language section
- templates: template parsing and the enwiktionary template families (inh/der/bor, desc, form-of, ...)
- langs: language codes, canonical names and headings from Module:languages
- etymology: etymology sections, ancestor chains and descendant traversal
"""
from .page import Wiktionary, section
from .langs import Languages
from .etymology import Resolver, etym_sections, etym_text, norm

__all__ = ["Wiktionary", "section", "Languages", "Resolver", "etym_sections", "etym_text", "norm"]
