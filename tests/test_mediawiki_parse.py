"""Regression tests for mediawiki_parse.strip()/replace().

Reproduces, as synthetic data, the markup-derived noise remaining in unknown_words.txt
recorded in ido/HANDOVER.md in the 2026-07-06 session (EasyTimeline extension syntax, tables generated only
after template expansion, interlanguage links), after confirming it on real articles (Kebekia, Azerbaijan, etc. in iowiki.db).
No re-download of the real data (iowiki.db, dumps) is needed.
"""

from mediawiki_tools.mediawiki_parse import strip


class TestTimelineExtension:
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
        assert "width" not in result
        assert "height" not in result
        assert "Ante la eventi" in result
        assert "Pos la eventi" in result


class TestTableGeneratedByTemplateExpansion:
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
        assert "align=" not in result
        assert "colspan=" not in result
        assert "Titolo" in result
        assert "Sequo" in result


class TestDroppedTagsInTemplates:
    """<ref>, <math> etc. inside a template appear only after template expansion, so their content
    must be dropped then too (iowiki: {{POLeIDO}} left a footnote in the middle of a sentence)."""

    def test_ref_in_template_is_dropped(self):
        templates = {"POLeIDO": '<ref name="POLeIDO">Propra nomi en [[Ido]].</ref>'}
        text = "'''Stal'''{{POLeIDO}} esas klubo.<ref>Fonto</ref> Fino."
        assert strip(templates, text) == "Stal esas klubo. Fino."

    def test_ref_around_template_is_dropped(self):
        assert strip({"Cite": "Libro"}, "A<ref>{{Cite}}</ref> B") == "A B"

    def test_non_text_tag_in_template_is_dropped(self):
        assert strip({"M": r"<math>\leftarrow</math>18ma"}, "La {{M}}.") == "La 18ma."


class TestInterlanguageLink:
    """Interlanguage links such as [[tr:İsmin hâlleri#...]] must be removed together with the link
    so that the language code does not leak into the plain text as a word."""

    def test_interlanguage_link_is_removed(self):
        text = "Ido esas linguo helpanta.\n[[tr:İsmin hâlleri#Belirtme durumu]]"
        result = strip({}, text)
        assert "tr:" not in result
        assert "İsmin" not in result
        assert "Ido esas linguo helpanta" in result

    def test_normal_wikilink_with_colon_like_prefix_is_unaffected(self):
        # [[File:...]] and [[Kategorio:...]] start with an uppercase letter, so they are not mistaken for language codes
        # (categories are handled separately by pcategory, so only File is checked here).
        text = "Videz [[File:Example.png|thumb|Priskribo di la imajo]]."
        result = strip({}, text)
        assert "Priskribo di la imajo" in result


class TestExistingBehaviorRegression:
    """Existing behavior (ordinary internal links, category removal, formatnum expansion) must not break."""

    def test_piped_wikilink_keeps_display_text(self):
        text = "Videz [[Pagino|texto]] por plu."
        result = strip({}, text)
        assert "texto" in result
        assert "Pagino" not in result

    def test_category_link_is_removed(self):
        text = "Kontenajo.\n[[Kategorio:Urbi]]"
        result = strip({}, text)
        assert "Kategorio" not in result
        assert "Urbi" not in result

    def test_formatnum_is_resolved_to_bare_number(self):
        text = "La populo esas {{formatnum:8350}} homi."
        result = strip({}, text)
        assert "8350" in result
        assert "formatnum" not in result

    def test_formatnum_ignores_case(self):
        # iowiki: {{Formatnum:147066}} (Port-Louis) lost the number
        assert strip({}, "ol havis {{Formatnum:147066}} habitanti.") == "ol havis 147066 habitanti."


class TestQuotes:
    """Bold/italic markup is removed as MediaWiki's Parser::doQuotes() reads it, so that the
    apostrophes it shows as text stay (iowiki: L''''Interkonsento di Helsinki''' was stripped to
    LInterkonsento, which became an unknown word)."""

    def test_bold_italic(self):
        assert strip({}, "''a'' '''b''' '''''c'''''") == "a b c"

    def test_four_apostrophes(self):
        assert strip({}, "L''''Interkonsento di Helsinki''' esas") == "L'Interkonsento di Helsinki esas"

    def test_more_than_five(self):
        assert strip({}, "a''''''b'''''") == "a'b"

    def test_odd_bold_after_single_letter(self):
        # both odd: the ''' after a single-letter word is an apostrophe followed by ''
        assert strip({}, "di l'''europa vecina politiko'' e") == "di l'europa vecina politiko e"

    def test_odd_bold_prefers_single_letter(self):
        assert strip({}, "'''abc''' l'''x'' y") == "abc l'x y"

    def test_per_line(self):
        assert strip({}, "''a\nb''") == "a\nb"

    def test_apostrophes_only_line(self):
        assert strip({}, "a\n''''''''''\nb") == "a\nb"


class TestCommentsAndHeadings:
    """A comment spanning lines was left in the text (with a heading-like line inside it), and
    "<==>" in the middle of a line was read as heading markup up to the next heading
    (iowiki: Listo pri papi)."""

    def test_multiline_comment(self):
        assert strip({}, "a\n<!--\n== Hidden ==\n-->\nb") == "a\nb"

    def test_heading(self):
        assert strip({}, "== Historio ==\n=== Detali ===  \nx") == "Historio\nDetali\nx"

    def test_double_arrow_in_line(self):
        source = "A <==> B\n=== 6ma yarcento ===\nC"
        assert strip({}, source) == "A <==> B\n6ma yarcento\nC"


class TestHorizontalRule:
    """"----" at the start of a line is a horizontal rule, not text; text after it stays."""

    def test_rule_line(self):
        assert strip({}, "a\n----\nb\n-------") == "a\nb"

    def test_text_after_rule(self):
        assert strip({}, "----b") == "b"

    def test_dashes_elsewhere(self):
        assert strip({}, "a ---- b\n --- c") == "a ---- b\n--- c"
