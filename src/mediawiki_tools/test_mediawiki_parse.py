"""Regression tests for mediawiki_parse.strip()/replace().

Reproduces, as synthetic data, the markup-derived noise remaining in unknown_words.txt
recorded in ido/HANDOVER.md in the 2026-07-06 session (EasyTimeline extension syntax, tables generated only
after template expansion, interlanguage links), after confirming it on real articles (Kebekia, Azerbaijan, etc. in iowiki.db).
No re-download of the real data (iowiki.db, dumps) is needed, and only the standard
library's unittest is used.
"""

import unittest

from mediawiki_tools.mediawiki_parse import strip


class TimelineExtension(unittest.TestCase):
    """The content of <timeline>...</timeline> is MediaWiki extension syntax (not Wikitext),
    so it must not pass through like other unknown tags; it has to be removed with its content."""

    def test_timeline_content_is_dropped(self):
        text = (
            "Ante la eventi.\n"
            "<timeline>\n"
            "ImageSize = width:420 height:320\n"
            "PlotArea = width:400 height:300\n"
            "</timeline>\n"
            "Pos la eventi."
        )
        result = strip({}, text)
        self.assertNotIn("width", result)
        self.assertNotIn("height", result)
        self.assertIn("Ante la eventi", result)
        self.assertIn("Pos la eventi", result)


class TableGeneratedByTemplateExpansion(unittest.TestCase):
    """When a {|...|} table is generated only as the result of template expansion (e.g.
    {{Maxim granda urbi|...}}), if table removal by ptable runs only before template expansion,
    remnants of table syntax (align="center" etc.) are left in the plain text."""

    def test_table_produced_by_template_is_stripped(self):
        templates = {
            "Maxim granda urbi": (
                '{| style="background-color:#F8F8F8;" align="center"\n'
                '|align="center" colspan="2" style="color:white;"| Rango\n'
                "|}"
            )
        }
        text = "Titolo.\n{{Maxim granda urbi|regiono=Kebekia}}\nSequo."
        result = strip(templates, text)
        self.assertNotIn("align=", result)
        self.assertNotIn("colspan=", result)
        self.assertIn("Titolo", result)
        self.assertIn("Sequo", result)


class InterlanguageLink(unittest.TestCase):
    """Interlanguage links such as [[tr:İsmin hâlleri#...]] must be removed together with the link
    so that the language code does not leak into the plain text as a word."""

    def test_interlanguage_link_is_removed(self):
        text = "Ido esas linguo helpanta.\n[[tr:İsmin hâlleri#Belirtme durumu]]"
        result = strip({}, text)
        self.assertNotIn("tr:", result)
        self.assertNotIn("İsmin", result)
        self.assertIn("Ido esas linguo helpanta", result)

    def test_normal_wikilink_with_colon_like_prefix_is_unaffected(self):
        # [[File:...]] and [[Kategorio:...]] start with an uppercase letter, so they are not mistaken for language codes
        # (categories are handled separately by pcategory, so only File is checked here).
        text = "Videz [[File:Example.png|thumb|Priskribo di la imajo]]."
        result = strip({}, text)
        self.assertIn("Priskribo di la imajo", result)


class ExistingBehaviorRegression(unittest.TestCase):
    """Existing behavior (ordinary internal links, category removal, formatnum expansion) must not break."""

    def test_piped_wikilink_keeps_display_text(self):
        text = "Videz [[Pagino|texto]] por plu."
        result = strip({}, text)
        self.assertIn("texto", result)
        self.assertNotIn("Pagino", result)

    def test_category_link_is_removed(self):
        text = "Kontenajo.\n[[Kategorio:Urbi]]"
        result = strip({}, text)
        self.assertNotIn("Kategorio", result)
        self.assertNotIn("Urbi", result)

    def test_formatnum_is_resolved_to_bare_number(self):
        text = "La populo esas {{formatnum:8350}} homi."
        result = strip({}, text)
        self.assertIn("8350", result)
        self.assertNotIn("formatnum", result)


if __name__ == "__main__":
    unittest.main()
