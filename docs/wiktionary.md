# Investigation of Wiktionary language-heading resolution

When `collect-lang` of `mediawiki_tools` (which extracts `==Language==` sections from Wiktionary pages) was run against the English, French, Esperanto, and Ido Wiktionaries, it turned out that only the French one (frwiktionary) could not be used to extract Ido headwords. This was initially recorded as caused by "a difference in module naming conventions (`Module:languages/data*` vs `Module:langues`)", but direct investigation of the real data showed that the true cause was something else. This file records the investigation and its conclusions. Related: `ido/PLAN.md` §6 and `ido/README.md` §5 in the interlinguistics repository (this investigation was done in that repository's Ido vocabulary pipeline).

## Background: how `db_make.py` resolves language headings

`mediawiki_tools/db_make.py` extracts the top-level heading lines (`==...==`) from the raw wikitext of each Wiktionary page with the regular expression `==([^=].*)==`, expands templates in the heading text, and records the result as the language name (the `idlang`/`langname` tables).

Template expansion is done by `mediawiki_parse.replace()`, which **cannot execute Lua module calls (`{{#invoke:...}}`) and removes parser function calls together with their content** (the `pmagicword.match(name)` branch in `replace()` in `mediawiki_parse.py`). In other words, a heading template can be resolved if its body consists only of plain strings and simple argument expansion, but if it calls a Lua module, the expansion result is an empty string.

## The actual heading notation in each Wiktionary

Using the page `abandonar` (Ido for "to abandon") as a common test case, the actual raw wikitext heading in each Wiktionary was checked.

| Wiki | Heading line of the `abandonar` page | Heading implementation |
|---|---|---|
| enwiktionary | `==Ido==` | Literal plain text (no template) |
| iowiktionary | `=={{io}}==` | `Shablono:io` = `[[Ido]]` (fixed-string template without arguments) |
| eowiktionary | `== Ido ==` | Literal plain text (no template) |
| frwiktionary | `== {{langue|io}} ==` | `Modèle:langue` = `{{#invoke:section langue|sectionLangue}}` (Lua call) |

en/io/eo all use **headings that need no Lua**, while only fr uses **a heading template implemented solely by a Lua module call**.

### Note: eowiktionary mixes two heading conventions

Native Esperanto headword pages (e.g. `domo`) use the template form `=={{Lingvo|eo}}==` (`Ŝablono:Lingvo`, also implemented by the Lua call `{{#invoke:mchklngcode|...}}`). On the other hand, entries for words in other languages (such as `abandonar`) use the plain-text heading `== Ido ==`. So eowiktionary does contain pages such as `domo` whose Lua resolution fails, but only plain-text-heading pages are involved in extracting Ido headwords (5 entries such as `abandonar`), so the extraction result is not affected.

## Demonstrating the frwiktionary failure mode

That the expansion of `{{langue|io}}` collapses to an empty string was confirmed with actual DB queries.

```sql
-- the lid (language ID) with the most entries and its number of aliases
SELECT lid, COUNT(*) FROM langname GROUP BY lid ORDER BY COUNT(*) DESC LIMIT 3;
-- 1|5143
-- 11|4
-- 2|2

-- canonical name (no=0) and sample aliases of lid=1 (the largest group)
SELECT no, name FROM langname WHERE lid=1 ORDER BY no LIMIT 10;
-- 0|            <- the canonical name is an empty string
-- 1|{{langue|fr}}
-- 2|{{langue|fro}}
-- 3|{{langue|af}}
-- 4|{{langue|it}}
-- ...

-- which lid {{langue|io}} (Ido) was resolved to
SELECT lid, no FROM langname WHERE name='{{langue|io}}';
-- 1|124   <- merely one of the aliases of the huge bucket above (lid=1)
```

`{{langue|io}}` is classified into **exactly the same `lid=1`** (whose canonical name is the empty string) as 5,143 kinds of language codes, including French itself (`{{langue|fr}}`). This is because `replace()` strips `{{#invoke:...}}` to an empty string for every language code, so they become indistinguishable. In the real data, 6,809,661 of 6,872,844 pages fall into this single bucket.

In contrast, `lid=121` (Ido), correctly resolved in eowiktionary, looks like this.

```sql
SELECT no, name FROM langname WHERE lid=121;
-- 0|Ido    <- the plain-text heading becomes the canonical name as-is
```

## Conclusions

- **Why frwiktionary fails**: not a difference in module naming conventions (`Module:languages/data*` vs `Module:langues`), but because the heading template `{{langue|xx}}` is **implemented solely through a Lua module call** and `db_make.py` cannot execute Lua, so whatever language code is passed, the result collapses to the same empty string.
- **Why en/io/eo succeed**: not because of any special handling in `mediawiki_tools`, but simply because these three Ido headings happened to be written as "plain heading text" or "a simple fixed-string template without Lua", so the existing simple template substitution logic resolved them by chance. eowiktionary also has a separate heading convention using a Lua template, like `domo`, which fails to resolve in the same way, but it does not affect the range of Ido headword extraction.
- **Next steps**: to include frwiktionary in the `known_words.txt` pipeline, `mediawiki_tools` needs to support simplified evaluation of `{{#invoke:...}}` calls (or direct parsing of the Lua data table `Module:langues/data`). For now, only downloading and indexing `frwiktionary.db` has been done, and extraction by `collect-lang` is deferred.

## Resolution: direct parsing of `Module:langues/data` (without building a Lua runtime)

Of the two options listed under "Next steps" above, the latter (direct parsing of the Lua data table) was adopted.

Checking the actual processing of the Lua module chain (`Modèle:langue` → `Module:section langue` → `Module:langues` → `Module:langues/data`) in the source of `Module:section langue` showed that it is **display-only processing** such as generating portal links, adding categories, and formatting HTML `<span>`s; the only essential part needed for extraction is the regular data table in `Module:langues/data` (7,175 of 7,205 lines match, confirmed on real data). Entries come in only two forms:

```lua
l['io'] = { name = 'ido', hasPronunciationAppendix = true, wiktionaryExists = true }  -- name definition
l['aar'] = aliasOf('aa')                                                              -- alias (just returns a copy of the target)
```

Executing Lua would require reproducing Scribunto's `mw` API (including page-existence queries such as `mw.title.new(...).exists`), a cost disproportionate to what it would gain. Scribunto itself is also GPL, so porting it or depending on it fits poorly with this project's licensing policy (no GPL tools).

`mediawiki_tools/db_make.py` already had `langcode()`, which parses the enwiktionary Lua data table `Module:languages/data*` with regular expressions, and `langcode_fr()` was added using the same technique for fr (checking the real data also confirmed that there are no chained `aliasOf` references, so one level of resolution suffices). In the heading-resolution loop of db_make.py, `{{langue|xx}}` is first resolved to the code itself (`io`) by `{{{1}}}` expansion, and then the result of `langcode_fr()` (`io`→`ido`) is applied. As a result, frwiktionary's Ido headings now resolve to their own lid, and extraction by `collect-lang` became possible (implementation in `src/mediawiki_tools/db_make.py`, tests in `tests/test_mediawiki_db_make.py`, Ido pipeline integration in `ido/PLAN.md` and `ido/README.md` of interlinguistics).
