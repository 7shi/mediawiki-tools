"""Regression tests for resolving frwiktionary's language heading `{{langue|xx}}`.

The body of `{{langue|io}}` is implemented as `{{#invoke:section langue|sectionLangue}}` (Lua),
and since mediawiki_tools cannot execute Lua, Ido headings collapsed into the same empty
string as more than 5,000 other language codes (see wiktionary.md).
This fix parses the data table of `Module:langues/data` itself directly with regular expressions,
avoiding Lua execution.
"""

from mediawiki_tools.db_make import langcode_fr
from mediawiki_tools.mediawiki_parse import replace


def lines(text):
    it = iter(text.splitlines(keepends=True))
    return it


class TestLangcodeFr:
    """Parse the two kinds of entry forms in `Module:langues/data`."""

    def test_name_entry(self):
        text = "l['io'] = { name = 'ido', hasPronunciationAppendix = true }\n"
        assert langcode_fr(lines(text)) == {"io": "ido"}

    def test_alias_entry_targets_code(self):
        text = (
            "l['aa'] = { name = 'afar', wiktionaryExists = true }\n"
            "l['aar'] = aliasOf('aa')\n"
        )
        assert langcode_fr(lines(text)) == {"aa": "afar", "aar": "afar"}

    def test_alias_entry_targets_name_key(self):
        text = (
            "l['vieux danois'] = { name = 'vieux danois' }\n"
            "l['ancien danois'] = aliasOf('vieux danois')\n"
        )
        assert langcode_fr(lines(text)) == {
            "vieux danois": "vieux danois",
            "ancien danois": "vieux danois",
        }

    def test_multiword_key(self):
        text = "l['a’ou de Bigong'] = { name = 'a’ou de Bigong', sortKey = 'aou Bigong' }\n"
        assert langcode_fr(lines(text)) == {"a’ou de Bigong": "a’ou de Bigong"}

    def test_alias_before_its_target_line(self):
        # In the actual data file the alias section comes after the name definitions,
        # but check that the result does not depend on order (aliases are resolved after reading all lines).
        text = (
            "l['aar'] = aliasOf('aa')\n"
            "l['aa'] = { name = 'afar', wiktionaryExists = true }\n"
        )
        assert langcode_fr(lines(text)) == {"aa": "afar", "aar": "afar"}


class TestLangueTemplateExpansion:
    """Check that {{langue|io}} can be resolved to the code itself ("io") by {{{1}}} expansion.
    The conversion to the canonical name ("ido") is done in db_make.run() by applying frdata (outside
    the scope of this test; the run() integration is checked by rebuilding the DB)."""

    def test_expands_to_code(self):
        templates = {"langue": "{{{1}}}"}
        assert replace(templates, "{{langue|io}}") == "io"
