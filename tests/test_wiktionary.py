"""Tests for mediawiki_tools.wiktionary on synthetic wikitext (no dump or DB needed)."""
import sqlite3

import pytest

from mediawiki_tools import collect_lang, paths, search_title
from mediawiki_tools.wiktionary import (Languages, Resolver, ReverseIndex, cognates, etym_sections, etym_text,
                                        etymology_pages, ipa_templates, norm, pron_scopes, section,
                                        select_ipa, strip_marks, subsections)
from mediawiki_tools.wiktionary import templates as T
from mediawiki_tools.wiktionary.etymology import extract_etymology


class FakePage:
    def __init__(self, text):
        self.text = text


class FakeDB(dict):
    """title -> wikitext, answering db[title] like mediawiki.DB."""

    def __getitem__(self, title):
        return FakePage(dict.__getitem__(self, title)) if title in self else None


class FakeWikt:
    """Wiktionary stand-in: lookup(title, heading) over a dict of pages."""

    def __init__(self, pages):
        self.db = FakeDB(pages)

    def lookup(self, title, heading):
        p = self.db[title]
        if p is None: return None, None
        if title.startswith("Reconstruction:"): return title, p.text
        sec = section(p.text, heading)
        return (title, sec) if sec else (None, None)


MODULES = {
    "Module:languages/code to canonical name": 'return {\n\t["la"] = "Latin",\n\t["en"] = "English",\n\t["fro"] = "Old French",\n'
        '\t["ine-pro"] = "Proto-Indo-European",\n\t["itc-pro"] = "Proto-Italic",\n\t["cel-gau"] = "Gaulish",\n}\n',
    "Module:etymology languages/code to canonical name": 'return {\n\t["la-vul"] = "Vulgar Latin",\n'
        '\t["xtg"] = "Transalpine Gaulish",\n}\n',
    "Module:languages/data/exceptional": 'local m = {}\n\nm["ine-pro"] = {\n\t"Proto-Indo-European",\n'
        '\t37178,\n\t"ine",\n\t"Latn",\n\ttype = "reconstructed",\n}\n\nreturn m\n',
    "Module:etymology languages/data": 'local m = {}\n\nm["la-vul"] = {\n\t"Vulgar Latin",\n\t37560,\n'
        '\t"la",\n}\n\nm["la-x"] = {\n\t"Test Latin",\n\tnil,\n\t"la-vul",\n}\n\n'
        'm["xtg"] = {\n\t"Transalpine Gaulish",\n\t29977,\n\t"cel-gau",\n}\n\nreturn m\n',
}


class TestTemplates:
    def test_flat_takes_innermost_templates(self):
        text = "From {{inh|en|enm|hert}}, {{m|la|cor|t={{gloss|heart}}}}."
        assert T.flat(text) == [("inh", "en|enm|hert"), ("gloss", "heart")]

    def test_walk_includes_outer_templates(self):
        text = "* {{desc|en|quick|qq=dialectal {{m|en|wick}}}} {{see desc}}"
        assert T.walk(text) == [("m", "en|wick"), ("desc", "en|quick|qq=dialectal \x00")]
        assert T.walk("{{m|la|cor|t={{gloss|heart}}}}") == [("gloss", "heart"), ("m", "la|cor|t=\x00")]

    def test_comments_are_ignored(self):
        text = "Borrowed from {{bor|sq|vec|ruga<!--||id-->}}, from {{der|sq|la|rūga}}.<!-- {{m|la|x}}"
        assert T.sources(text, "sq") == [("bor", "vec", "ruga"), ("der", "la", "rūga")]
        assert T.walk(text) == [("bor", "sq|vec|ruga"), ("der", "sq|la|rūga")]
        assert [t.name for t in T.parse(text)] == ["bor", "der"]

    def test_resolve_db(self, tmp_path, monkeypatch):
        monkeypatch.setenv(paths.ENV, str(tmp_path))
        f = tmp_path / "x.db"; f.write_bytes(b"")
        assert paths.resolve_db(str(f)) == str(f)
        (tmp_path / "db" / "w").mkdir(parents=True); (tmp_path / "db" / "w" / "w.db").write_bytes(b"")
        assert paths.resolve_db("w") == str(tmp_path / "db" / "w" / "w.db")
        with pytest.raises(SystemExit):
            paths.resolve_db("enwiktionary")
        assert not (tmp_path / "enwiktionary").exists()

    def test_positional_drops_named(self):
        assert T.positional("en|la|cor|t=heart| pos=n ") == ["en", "la", "cor"]

    def test_etymons(self):
        text = "{{etymon|fr|id=x|:inh|fro:a-<id:pre>|:bor|la:ab}} {{ety|en|:bor|fr:a}}"
        assert T.etymons(text, "fr") == [("inh", "fro", "a-"), ("bor", "la", "ab")]
        assert len(T.etymons(text)) == 3
        assert T.etymons("{{etymon|sa|:der|दत्<id:tooth>|:inh|ine-pro:*h₃dónts<id:tooth>}}") == [
            ("inh", "ine-pro", "*h₃dónts")]  # a colon inside a modifier is no language prefix
        assert T.etymons("{{ety|la|:inh|itc-pro:*makros<ety:inh<ine-pro:*mh₂ḱrós<t:long>>>}}") == [
            ("inh", "itc-pro", "*makros"), ("inh", "ine-pro", "*mh₂ḱrós")]  # nested sources

    def test_strip_links(self):
        assert T.strip_links("[[nuit]], [[a|b]]") == "nuit, a|b"

    def test_split_args(self):
        assert T.split_args("ga|/ɾˠiː/|a=Connacht") == (["ga", "/ɾˠiː/"], {"a": "Connacht"})

    def test_strip_nested(self):
        assert T.strip_nested("a{{x|{{y}}}}b{{z}}") == "ab"

    def test_sources_falls_back_to_display_term(self):
        text = "{{inh|fr|la|cor}} {{der|fr|la||cordis}} {{bor|en|fr|cœur}} {{m|la|x}}"
        assert T.sources(text, "fr") == [("inh", "la", "cor"), ("der", "la", "cordis")]

    def test_parse_nested(self):
        text = "{{IPA|ga|/kʲɾʲiː/|a={{accent|Connacht}}}} and {{l|en|[[heart|hearts]]}}"
        ts = T.parse(text)
        assert [t.name for t in ts] == ["IPA", "l"]
        assert ts[0].positional == ["ga", "/kʲɾʲiː/"] and ts[0].named == {"a": "{{accent|Connacht}}"}
        assert ts[1].arg(2) == "[[heart|hearts]]" and ts[1].arg(3) == ""
        assert [t.name for t in T.parse(text, recursive=True)] == ["IPA", "accent", "l"]

    def test_sources_any_language_and_links(self):
        text = "{{inh|fr|la|cor}} {{der|en|la|cordis}} {{m|la|cors}} {{cog|grc|καρδία}} {{l|la|}}"
        assert T.sources(text) == [("inh", "la", "cor"), ("der", "la", "cordis")]
        assert T.sources(text, links={"m", "cog", "l"})[2:] == [("m", "la", "cors"), ("cog", "grc", "καρδία")]

    def test_sources_calques_and_language_lists(self):
        text = ("{{calque|el|fr|télévision|nocap=1}} {{sl|el|fr,en|projection}} {{cal|el|fr|automobile}} "
                "{{bor|el|en|internet}}")
        assert T.sources(text, "el") == [("bor", "en", "internet")]  # calques only on request
        assert T.sources(text, "el", families=T.CALQUE) == [
            ("calque", "fr", "télévision"), ("sl", "fr", "projection"), ("sl", "en", "projection"),
            ("cal", "fr", "automobile")]
        assert T.sources(text, "el", families=T.SOURCE | T.CALQUE)[-1] == ("bor", "en", "internet")

    def test_kind(self):
        assert (T.kind("inh+"), T.kind(" lbor "), T.kind("der")) == ("inherited", "borrowed", None)
        assert (T.kind("cal"), T.kind("semantic loan"), T.kind("psm")) == (
            "calque", "semantic loan", "phono-semantic matching")

    def test_form_of(self):
        m = T.FORM_OF.search("# {{lenition of|sga|cride}}")
        assert (m[1], m[2]) == ("sga", "cride")


ENTRY = """==Latin==

===Etymology 1===
From {{inh|la|itc-pro|*kord}}, from {{inh|la|ine-pro|*ḱḗr}}.

====Noun====
{{la-noun|cor<3>}}

===Etymology 2===
Unrelated.

==English==
"""


class TestSections:
    def test_section(self):
        assert section(ENTRY, "English") == "==English==\n"
        assert section(ENTRY, "Latin").startswith("==Latin==\n\n===Etymology 1===")
        assert section(ENTRY, "French") is None

    def test_etym_sections_include_subsections(self):
        secs = etym_sections(ENTRY)
        assert len(secs) == 2
        assert "====Noun====" in secs[0] and "Unrelated." in secs[1] and "English" not in secs[1]

    def test_etym_text_drops_other_subsections(self):
        et = etym_text(ENTRY)
        assert "itc-pro" in et and "la-noun" not in et and "Unrelated." in et

    def test_extract_etymology(self):
        body = "===Etymology===\nFrom x.\n\n===Noun===\n{{head}}\n\n===Etymology 2===\nFrom y."
        assert extract_etymology(body) == "===Etymology===\nFrom x.\n\n===Etymology 2===\nFrom y."
        assert extract_etymology("===Noun===\n{{head}}") == ""

    def test_norm(self):
        assert norm("*ḱḗr-") == "ker" and norm("Ā·b") == "ab"

    def test_strip_marks(self):
        assert strip_marks("cōrdĭs", "\u0304") == "cordĭs"

    def test_subsections(self):
        text = ("==Latin==\n===Noun===\nx\n====Derived terms====\n* {{l|la|cordatus}}\n"
                "====Related terms====\n* {{l|la|cordialis}}\n===References===\nr\n")
        got = subsections(text, "Derived terms|Related terms")
        assert [h for h, _ in got] == ["Derived terms", "Related terms"]
        assert got[0][1] == "* {{l|la|cordatus}}" and "References" not in got[1][1]

    def test_cognates(self):
        text = ("===Etymology===\nCognate with {{cog|en|heart}}, {{cognate|de|Herz}}, {{cog|en|heart}}.\n"
                "===Noun===\n{{cog|en|core}}\n")
        assert cognates(text, ("en", "de", "nl")) == {"en": ["heart"], "de": ["Herz"], "nl": []}


class TestRelation:
    LA = {"la", "la-vul", "la-med"}

    def test_inherited_borrowed_derived(self):
        from mediawiki_tools.wiktionary import relation
        coeur = "===Etymology===\n{{inh+|fr|frm|coeur}}, from {{inh|fr|fro|cuer}}, from {{inh|fr|la|cor}}."
        courage = "===Etymology===\n{{inh|fr|fro|corage}}, from {{inh|fr|la-vul|*corāticum}}, from {{der|fr|la|cor}}."
        en = "===Etymology===\n{{inh|en|enm|corage}}, from {{bor|en|fro|corage}}, from {{der|en|la|cor}}."
        assert relation(coeur, "fr", self.LA) == relation(courage, "fr", self.LA) == "inherited"
        assert relation(en, "en", self.LA) == "derived" and relation(en, "en", {"fro"}) == "borrowed"
        assert relation("{{ety|fr|:bor|la-med:cordiālis}}", "fr", self.LA) == "borrowed"
        assert relation(coeur, "fr", {"grc"}) is None

    def test_term_selects_etymology_and_via(self):
        from mediawiki_tools.wiktionary import relation
        text = "===Etymology 1===\n{{bor|fr|la|chorus}}\n===Etymology 2===\n{{inh|fr|la|cor}}\n"
        assert relation(text, "fr", self.LA) == "borrowed"
        assert relation(text, "fr", self.LA, term="cor") == "inherited"
        short = "{{inh|fr|fro|cuer}}, ultimately from {{m|la|cor}} via {{der|fr|la|cor}}"
        assert relation(short, "fr", self.LA) == "derived"
        assert relation(short, "fr", self.LA, via={"fro"}) == "inherited"

    def test_calques(self):
        from mediawiki_tools.wiktionary import relation
        ALL = T.SOURCE | T.CALQUE
        calque = "===Etymology===\nFrom {{af|el|τηλε-|όραση}}, a {{calque|el|fr|télévision|nocap=1}}."
        semantic = "{{lbor|el|grc|ἐπιρροή}} with {{sl|el|fr|influence|nocap=1}}."
        assert relation(calque, "el", {"fr"}) is None and relation(semantic, "el", {"fr"}) is None
        assert relation(calque, "el", {"fr"}, families=T.CALQUE) == "calque"
        assert relation(semantic, "el", {"fr"}, families=ALL) == "semantic loan"  # not the lbor: Greek is no parent
        assert relation("{{etymon|el|:sl|fr:influence}}", "el", {"fr"}, families=ALL) == "semantic loan"
        assert relation("{{etymon|el|:sl|fr:influence}}", "el", {"fr"}) is None
        assert relation("{{etymon|el|:bor|fr:influence}}", "el", {"fr"}, families=T.CALQUE) is None
        assert relation(calque, "el", {"en"}, families=ALL) is None
        # an inherited term of a parent still comes first
        mixed = "{{inh|el|grc-koi|πόρτα}} {{cal|el|fr|porte}}"
        assert relation(mixed, "el", {"fr", "grc-koi"}, families=ALL) == "inherited"


class TestPron:
    TEXT = ("===Pronunciation===\n* {{IPA|ga|/bʲɛɾʲ/|a=Munster}}\n* {{IPA|ga|/bʲɛɾʲ/|[bʲɛɾʲ]|a=Galway}}\n"
            "* {{IPA|ga|[bʲeːɾʲ]}}\n* {{IPA|cy|/kar/{{q|x}}}}\n")

    def test_ipa_templates(self):
        assert ipa_templates(self.TEXT, "ga") == [(["/bʲɛɾʲ/"], "Munster"), (["/bʲɛɾʲ/"], "Galway")]
        assert ipa_templates(self.TEXT, "ga", phonetic=True)[1:] == [
            (["/bʲɛɾʲ/", "[bʲɛɾʲ]"], "Galway"), (["[bʲeːɾʲ]"], "")]
        assert ipa_templates(self.TEXT, "cy") == [(["/kar/"], "")]  # nested template removed

    def test_select_ipa(self):
        e = [(["/a/"], "Munster"), (["/b/"], ""), (["/c/"], "North Wales"), (["/d/"], "Galway")]
        assert select_ipa(e, ["Galway", "Connacht"]) == "/d/"
        assert select_ipa(e, ["Connacht"]) == "/b/"
        assert select_ipa(e, [("cy-N", "North")]) == "/c/"
        assert select_ipa(e[:1], ["Connacht"]) == "/a/"
        assert select_ipa(e[:1], ["Connacht"], fallback=False) is None and select_ipa([]) is None

    def test_pron_scopes(self):
        assert pron_scopes("x") == ["x"]
        text = "===Pronunciation===\np\n===Etymology 1===\ne1\n===Etymology 2===\ne2\n"
        assert pron_scopes(text, 2) == ["\ne2\n", "===Pronunciation===\np\n", text]
        assert pron_scopes(text)[0] == pron_scopes(text, 5)[0] == "\ne1\n"


class TestLanguages:
    def test_names_parents_and_headings(self):
        L = Languages(FakeDB(MODULES))
        assert L.name("xtg") == "Transalpine Gaulish" and L.heading("xtg") == "Gaulish"
        assert L.parent("la-vul") == "la" and L.heading("la-vul") == "Latin"
        assert L.code("Latin") == "la" and L.name("zz") is None

    def test_varieties(self):
        L = Languages(FakeDB(MODULES))
        assert L.varieties("la") == {"la", "la-vul", "la-x"} and L.varieties("en") == {"en"}

    def test_reconstructed(self):
        L = Languages(FakeDB(MODULES))
        assert L.is_reconstructed("ine-pro") and L.is_reconstructed("itc-pro")  # type / -pro
        assert not L.is_reconstructed("la")
        assert L.title("ine-pro", "*ḱḗr") == "Reconstruction:Proto-Indo-European/ḱḗr"
        assert L.title("la", "cor") == "cor"

    def test_extra_names(self):
        L = Languages(FakeDB(MODULES), extra={"cel-gae-pro": "Proto-Goidelic"})
        assert L.heading("cel-gae-pro") == "Proto-Goidelic"


PAGES = dict(MODULES, **{
    "cor": ENTRY,
    "cordis": "==Latin==\n\n===Noun===\n# {{inflection of|la|cor||gen|s}}\n",
    "corde": "==Latin==\n\n===Etymology===\nFrom {{inh|la|itc-pro|*kordi}}.\n\n"
             "===Noun===\n# {{inflection of|la|cor||abl|s}}\n",
    "Reconstruction:Proto-Italic/kord": "===Etymology===\nFrom {{inh|itc-pro|ine-pro|*ḱḗr}}.\n\n"
                                        "====Descendants====\n* {{desc|la|cor}}\n",
    "Reconstruction:Proto-Indo-European/ḱḗr": "====Descendants====\n* {{l|itc-pro|*kord}}\n"
                                              "** {{desc|la|cor}}\n* {{desc|en|heart}}\n",
    "caput": "==Latin==\n\n====Descendants====\n* {{desc|fro|chief}}\n* {{desc|en|capital|bor=1}}\n",
    "chief": "==Old French==\n\n====Descendants====\n* {{desc|fr|chef}}\n* {{desc|en|chief|bor=1}}\n",
})


class TestResolver:
    def resolver(self, codes=None):
        w = FakeWikt(PAGES)
        return Resolver(w, Languages(w.db), codes)

    def test_get_and_codes(self):
        r = self.resolver()
        assert r.get("la", "cor")[0] == "cor"
        assert r.get("ine-pro", "*ḱḗr")[0] == "Reconstruction:Proto-Indo-European/ḱḗr"
        assert r.get("la", "cōr")[0] == "cor"  # macron dropped on retry
        assert self.resolver(codes={"en"}).get("la", "cor") == (None, None)

    def test_reconstructed_term_of_attested_language(self):
        w = FakeWikt({**PAGES, "Reconstruction:Latin/corem": "==Latin==\n===Etymology===\nFrom {{m|la|cor}}.\n"})
        r = Resolver(w, Languages(w.db))
        assert r.get("la-vul", "*corem")[0] == "Reconstruction:Latin/corem"
        assert r.get("la-vul", "*corēm")[0] == "Reconstruction:Latin/corem"  # macron dropped on retry
        assert r.get("la", "cor")[0] == "cor" and r.get("la-vul", "*nihil") == (None, None)
        assert r.langs.title("la-vul", "*corem") == "Reconstruction:Latin/corem"
        assert r.langs.title("la", "cor") == "cor"

    def test_lemma(self):
        r = self.resolver()
        t, body = r.get("la", "cordis")
        assert r.lemma("la", t, body)[0] == "cor"

    def test_ancestors(self):
        r = self.resolver()
        _, body = r.get("la", "cor")
        assert r.ancestors("la", body) == [("itc-pro", "*kord"), ("ine-pro", "*ḱḗr")]

    def test_ancestors_from_etymon(self):
        w = FakeWikt({**PAGES, "corx": "==Latin==\n===Etymology===\n{{etymon|la|:inh|itc-pro:*kord<id:heart>}}\n"})
        r = Resolver(w, Languages(w.db))
        _, body = r.get("la", "corx")
        assert r.ancestors("la", body) == [("itc-pro", "*kord"), ("ine-pro", "*ḱḗr")]

    def test_ancestors_language_list(self):
        body = "===Etymology===\n{{bor|fr|ru,uk|борщ}}\n"
        assert self.resolver().ancestors("fr", body, target="ru") == [("ru", "борщ"), ("uk", "борщ")]

    def test_reach_follows_reconstructed_descendant_lines(self):
        r = self.resolver()
        got = r.reach("ine-pro", "*ḱḗr", 2)
        assert {("itc-pro", "kord"), ("la", "cor"), ("en", "heart")} <= got
        assert r.reach_paths("ine-pro", "*ḱḗr", 2)[("la", "cor")] == [("ine-pro", "*ḱḗr")]

    def test_reach_reads_descendant_sections_only(self):
        w = FakeWikt({**PAGES,
            "Reconstruction:Proto-Indo-European/ḱḗr": "===Etymology===\n* {{m|ine-pro|*kerd-}}\n"
                "====Descendants====\n* {{desc|itc-pro|*kordx|*kord}}\n"
                "* {{desc|en|heart|qq={{m|en|hart}}}}\n====Related terms====\n* {{l|ine-pro|*ḱerd-}}\n",
            "Reconstruction:Proto-Italic/kord": "===Etymology===\nFrom {{inh|itc-pro|ine-pro|*ḱḗr}}; "
                "compare {{cog|grc|καρδία}}.\n====Descendants====\n* {{desc|la|cor}}\n"})
        r = Resolver(w, Languages(w.db))
        paths = r.reach_paths("ine-pro", "*ḱḗr", 3)
        assert paths[("la", "cor")] == [("ine-pro", "*ḱḗr"), ("itc-pro", "*kord")]  # the 2nd desc term
        assert ("en", "heart") in paths  # outer template of a nested one
        assert not {("ine-pro", "kerd-"), ("ine-pro", "ḱerd-"), ("grc", "καρδια")} & set(paths)
        assert r.get("itc-pro", "*kō̆rd")[0] == "Reconstruction:Proto-Italic/kord"  # macrons dropped too
        w = FakeWikt({**PAGES, "Reconstruction:Proto-Italic/kord": "====Descendants====\n* {{bor|xx|la,osc|cor}}\n"})
        paths = Resolver(w, Languages(w.db)).reach_paths("itc-pro", "*kord", 0)
        assert {("la", "cor"), ("osc", "cor")} <= set(paths) and ("la,osc", "cor") not in paths

    def test_reach_keeps_affixes_apart(self):
        from mediawiki_tools.wiktionary import affix_key
        assert (affix_key("-son"), affix_key("*son"), affix_key("*mer-"), affix_key("-")) == ("-son", "son", "mer-", "")
        w = FakeWikt({**PAGES, "Reconstruction:Proto-Indo-European/ḱḗr": "====Descendants====\n* {{desc|en|-hart}}\n"})
        paths = Resolver(w, Languages(w.db)).reach_paths("ine-pro", "*ḱḗr", 1)
        assert ("en", "-hart") in paths and ("en", "hart") not in paths


    def test_descendants(self):
        r = self.resolver()
        assert r.descendants("la", "caput", "en") == [("capital", True, ())]
        assert r.descendants("la", "caput", "fr", via={"fro"}) == []
        assert r.descendants("la", "caput", "en", via={"fro"}, depth=1) == [
            ("chief", True, (("fro", "chief"),)), ("capital", True, ())]
        assert r.descendants("ine-pro", "*ḱḗr", "itc-pro", names={"l"}) == [("*kord", False, ())]


ETYM = {"cœur": "\n===Etymology===\nFrom {{inh|fr|fro|cuer}}, from {{inh|fr|la|cor}}.\n",
        "cordial": "\n===Etymology===\nFrom {{der|fr|la|cōrdiālis}}, from {{m|la|cor}}.\n",
        "chœur": "\n===Etymology===\nFrom {{bor|fr|la|chorus}}; compare {{inh|en|la|cor}}.\n"}


class TestReverseIndex:
    def test_get(self):
        idx = ReverseIndex(ETYM, "fr")
        assert idx.get("cor") == {"cœur": "inh"}
        assert idx.get("cordialis", {"la"}) == {"cordial": "der"} and idx.get("cor", {"fro"}) == {}
        assert ReverseIndex({"x": "{{der|fr|la|-}}"}).get("-") == {}

    def test_links_and_any_language(self):
        idx = ReverseIndex(ETYM, links={"m"})
        assert list(idx.get("cor")) == ["cœur", "cordial", "chœur"]  # order of the pages
        assert idx.get("cor")["cordial"] == "m"

    def test_calques(self):
        pages = {"τηλεόραση": "{{calque|el|fr|télévision}}", "προβολή": "{{sl|el|fr,en|projection}}"}
        assert ReverseIndex(pages, "el").terms == {}
        idx = ReverseIndex(pages, "el", families=T.CALQUE)
        assert idx.get("télévision") == {"τηλεόραση": "calque"}
        assert idx.get("projection", {"en"}) == {"προβολή": "sl"}  # fr,en: one entry per language
        assert ReverseIndex({"x": "{{cal|el|fr|a||display}}"}, "el", families=T.CALQUE).get("a") == {"x": "cal"}


class TestCollected:
    def test_read_roundtrip(self, tmp_path):
        p = tmp_path / "French.etymology.txt"
        p.write_text("<!-- <title>a</title> -->\n\nx\n\n<!-- <title>b</title> -->\n\ny\n", encoding="utf-8")
        assert collect_lang.read(p) == {"a": "\nx\n\n", "b": "\ny\n"}

    def test_etymology_pages_cache(self, tmp_path, monkeypatch):
        monkeypatch.setenv(paths.ENV, str(tmp_path))
        monkeypatch.setattr(paths, "dump_name", lambda wiki: f"{wiki}-20260601")
        with pytest.raises(FileNotFoundError):
            etymology_pages("French", build=False)
        d = tmp_path / "cache" / "enwiktionary-20260601"
        d.mkdir(parents=True)
        (d / "French.etymology.txt").write_text("<!-- <title>a</title> -->\n\nx\n", encoding="utf-8")
        assert etymology_pages("French", build=False) == {"a": "\nx\n"}


class TestSearchTitle:
    def make_db(self, path):
        conn = sqlite3.connect(path)
        conn.executescript("""
            CREATE TABLE pages(id INTEGER PRIMARY KEY, sid INTEGER, ns INTEGER, redirect INTEGER, title TEXT);
            CREATE TABLE idlang(id INTEGER, lid INTEGER);
            CREATE TABLE langname(lid INTEGER, no INTEGER, name TEXT);
            INSERT INTO pages VALUES (1, 0, 0, 0, 'beirid'), (2, 0, 0, 0, 'Ériu'), (3, 0, 0, 0, 'beir'),
                (4, 0, 118, 0, 'Reconstruction:Proto-Celtic/wīros'),
                (5, 0, 118, 0, 'Reconstruction:Proto-Balto-Slavic/pílˀnas');
            INSERT INTO idlang VALUES (1, 1), (2, 1), (3, 2);
            INSERT INTO langname VALUES (1, 0, 'Old Irish'), (2, 0, 'Irish');
        """)
        conn.commit(); conn.close()

    def test_search(self, tmp_path):
        db = tmp_path / "x.db"
        self.make_db(db)
        assert dict(search_title.search(db, ["eriu", "beiri", "bei"], "Old Irish")) == {
            "eriu": ["Ériu"], "beiri": ["~beirid"], "bei": []}
        assert dict(search_title.search(db, ["wiros"], "Reconstruction:Proto-Celtic")) == {
            "wiros": ["Reconstruction:Proto-Celtic/wīros"]}
        # a reconstructed language by name; modifier letters (ˀ) are ignored
        assert dict(search_title.search(db, ["pilnas"], "Proto-Balto-Slavic")) == {
            "pilnas": ["Reconstruction:Proto-Balto-Slavic/pílˀnas"]}
        with pytest.raises(SystemExit):
            list(search_title.search(db, ["x"], "Proto-Nothing"))

    def test_stored_keys(self, tmp_path, monkeypatch):
        monkeypatch.setenv(paths.ENV, str(tmp_path))
        db = tmp_path / "x.db"
        self.make_db(db)
        with sqlite3.connect(db) as conn:
            conn.executescript("""
                CREATE TABLE settings(key TEXT PRIMARY KEY, value TEXT);
                INSERT INTO settings VALUES ('target', '/d/sgawiktionary-20260601-pages-articles-multistream.xml.bz2');
                INSERT INTO pages VALUES (6, 0, 0, 0, 'beiride'), (7, 0, 0, 0, 'beirithe');
            """)
        keys = tmp_path / "cache" / "sgawiktionary-20260601" / search_title.KEYS_FILE
        assert dict(search_title.search(db, ["eriu", "bei", "beir"], "Old Irish")) == {
            "eriu": ["Ériu"], "bei": [], "beir": ["~beirid"]}   # beir is Irish
        assert keys.exists()
        # without a language: near matches shortest first, at most 2 letters longer
        assert dict(search_title.search(db, ["eriu", "beiri", "beir"])) == {
            "eriu": ["Ériu"], "beiri": ["~beirid", "~beiride"], "beir": ["beir"]}
        # stored keys of another key version are rebuilt
        with sqlite3.connect(keys) as k:
            k.execute("UPDATE meta SET value = '0'")
            k.execute("DELETE FROM keys")
        assert dict(search_title.search(db, ["eriu"])) == {"eriu": ["Ériu"]}
        assert [p.name for p in keys.parent.iterdir()] == [search_title.KEYS_FILE]

    def test_key(self):
        assert search_title.key("Þórr-·") == "thorr"
        assert search_title.key("*pílˀnas") == "pilnas" and search_title.key("gʷʰer") == "gwher"



class TestCLI:
    def test_wikt_entry(self, monkeypatch, capsys):
        from mediawiki_tools import wikt_entry, wiktionary
        monkeypatch.setattr(wiktionary, "Wiktionary", lambda db: FakeWikt(PAGES))
        monkeypatch.setattr(paths, "db_path", lambda wiki: None)
        with pytest.raises(SystemExit) as e:
            wikt_entry.main(["-e", "Latin", "cōr"])
        out = capsys.readouterr().out
        assert e.value.code == 0 and out.startswith("<!-- cor -->\n") and "itc-pro" in out and "la-noun" not in out
        with pytest.raises(SystemExit) as e:
            wikt_entry.main(["la", "nihil"])
        assert e.value.code == 1 and "not found: nihil (Latin)" in capsys.readouterr().out

    def test_wikt_cites(self, monkeypatch, capsys):
        from mediawiki_tools import wikt_cites, wiktionary
        names = "Module:languages/code to canonical name"
        mods = {**MODULES, names: MODULES[names].replace("}", '\t["fr"] = "French",\n}')}
        monkeypatch.setattr(paths, "open_db", lambda wiki: FakeDB(mods))
        monkeypatch.setattr(wiktionary, "etymology_pages", lambda lang, wiki: ETYM)
        wikt_cites.main(["fr", "Latin", "cor"])
        assert capsys.readouterr().out == "cœur\tinh\tinherited\n"
        wikt_cites.main(["-l", "French", "la", "cor"])
        assert capsys.readouterr().out.split("\n")[:2] == ["cœur\tinh\tinherited", "cordial\tm\tderived"]
        wikt_cites.main(["fr", "la"])  # without terms: every entry citing Latin
        assert capsys.readouterr().out.split("\n") == [
            "cœur\tcor\tinherited", "cordial\tcōrdiālis\tderived", "chœur\tchorus\tborrowed", ""]
        # calques are counted with -c only
        greek = {"τηλεόραση": "\n===Etymology===\n{{af|el|τηλε-|όραση}}, a {{calque|el|fr|télévision|nocap=1}}.\n"}
        mods = {**mods, names: mods[names].replace("}", '\t["el"] = "Greek",\n}')}
        monkeypatch.setattr(paths, "open_db", lambda wiki: FakeDB(mods))
        monkeypatch.setattr(wiktionary, "etymology_pages", lambda lang, wiki: greek)
        wikt_cites.main(["-c", "Greek", "fr", "television"])
        assert capsys.readouterr().out == "τηλεόραση\tcalque\tcalque\n"
        wikt_cites.main(["-c", "Greek", "fr"])  # every entry calquing a French term
        assert capsys.readouterr().out == "τηλεόραση\ttélévision\tcalque\n"
        wikt_cites.main(["Greek", "fr", "television"])
        assert capsys.readouterr().out == ""

    def test_wikt_reach(self, monkeypatch, capsys):
        from mediawiki_tools import wikt_reach, wiktionary
        monkeypatch.setattr(wiktionary, "Wiktionary", lambda db: FakeWikt(PAGES))
        monkeypatch.setattr(paths, "db_path", lambda wiki: None)
        wikt_reach.main(["ine-pro", "*ḱḗr", "la:cōr", "Latin:cordis", "en:heart", "la:caput", "la:nihil"])
        assert capsys.readouterr().out.split("\n") == [
            "✓\tla\tcōr", "✓\tla\tcordis\tlemma cor", "✓\ten\theart\tno entry",
            "✗\tla\tcaput\tetymology: no ine-pro", "✗\tla\tnihil\tno entry", ""]
        wikt_reach.main(["ine-pro", "*ḱḗr", "la:", "en:"])  # LANG: alone lists the terms reached
        assert capsys.readouterr().out == "✓\tla\tcor\n✓\ten\theart\tno entry\n"
        # an inflected form with an etymology of its own is still matched by its lemma
        wikt_reach.main(["ine-pro", "*ḱḗr", "la:corde"])
        assert capsys.readouterr().out == "✓\tla\tcorde\tlemma cor\n"
        wikt_reach.main(["-v", "ine-pro", "*ḱḗr", "la:cor"])
        assert capsys.readouterr().out == "✓\tla\tcor\tpath: ine-pro *ḱḗr\n"
        # an etymology citing the root that the root's lists do not reach: a one-way link, ✓
        pages = {**PAGES, "Reconstruction:Proto-Indo-European/ḱḗr": "====Descendants====\n* {{desc|en|heart}}\n"}
        monkeypatch.setattr(wiktionary, "Wiktionary", lambda db: FakeWikt(pages))
        wikt_reach.main(["ine-pro", "*ḱḗr", "la:cor"])
        assert capsys.readouterr().out == "✓\tla\tcor\tetymology: *ḱḗr (one-way link)\n"
        with pytest.raises(SystemExit):
            wikt_reach.main(["ine-pro", "*ḱḗr", "cor"])

    def test_lua_page_calls(self, monkeypatch):
        from mediawiki_tools import lua
        db = FakeDB({"kalnas": "==Lithuanian==\n{{lt-pr|kálnas}}\n{{lt-noun|kálnas}}\n",
                     "Template:lt-pr": "{{#invoke:lt-pron|show}}<noinclude>{{documentation}}</noinclude>",
                     "Template:lt-noun": "{{#invoke:lt-headword|show}}"})
        monkeypatch.setattr(paths, "open_db", lambda wiki: db)
        assert lua.page_calls("enwiktionary", "kalnas", "lt-pron", "show") == ["{{lt-pr|kálnas}}"]
        assert lua.page_calls("enwiktionary", "kalnas", "sga-IPA", "show") == []
        assert lua.page_calls("enwiktionary", "nope", "lt-pron", "show") is None
        assert "{{lt-pr|kálnas}}" in lua.hint("enwiktionary", "kalnas", "lt-pron", "show")
        assert "no template" in lua.hint("enwiktionary", "kalnas", "sga-IPA", "show")
