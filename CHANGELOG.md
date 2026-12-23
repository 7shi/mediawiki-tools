# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- `wiktionary.templates`: calques are read with `sources(text, code, links, families=CALQUE)` (`{{calque}}`,
  `{{cal}}`, `{{clq}}`, `{{partial calque}}`, `{{sl}}` semantic loan, `{{psm}}` phono-semantic matching;
  inh/der/bor only by default, as before), `kind()` gives their kind, and `ReverseIndex()` and `relation()`
  take the same `families` (`relation()` then also returns "calque", "semantic loan" and "phono-semantic
  matching")
- `wikt-cites -c` (`--calque`): also count calques and semantic loans (which Greek words calque a French term)

### Fixed

- A list of languages in a source template (`{{sl|el|fr,en|projection}}`, `{{bor|fr|ru,uk|борщ}}`) is split
  into its languages by `sources()`, `Resolver.ancestors()` and `reach_paths()` instead of being read as one
  code
- `mediawiki_parse.strip()` removes bold/italic markup as MediaWiki reads it (`strip_quotes()`), keeping the
  apostrophes it shows as text: `L''''Interkonsento'''` gives `L'Interkonsento` instead of `LInterkonsento`,
  and `l'''europa''` gives `l'europa`. Lines of apostrophes only are dropped, as before
- `mediawiki_parse.strip()` also drops `<ref>`, `<gallery>`, `<math>` and `<timeline>` that come from templates,
  with their content. They were removed only before template expansion, so a footnote in a template was left in
  the middle of the sentence
- `mediawiki_parse.strip()` reads `formatnum` in any case: `{{Formatnum:147066}}` lost its number

## [0.7.1] - 2026-12-01

### Changed

- `search-title` stores the search keys of the titles per dump (`<data>/cache/<wiki>-<date>/titlekeys.db`) and
  looks terms up in them: a search takes a fraction of a second instead of a minute (English Wiktionary), after
  a first search that builds the keys (about 1.5 minutes, 200 MB); `KEY_VERSION` rebuilds them when `key()`
  changes. Near matches are listed shortest first

## [0.7.0] - 2026-11-30

### Added

- `wikt-cites LANGUAGE SOURCE` without terms lists every entry citing a term of SOURCE, with the cited
  terms and the relation (which Albanian words come from Proto-Indo-European)
- `wikt-reach ROOT LANG:` with a language only lists the terms of LANG that the descendant lists reach
  (candidate cognates); `Resolver.reach_forms()` keeps the terms as written

### Changed

- Commands taking a DB (`search-title`, `mediawiki`, `collect-lang`, `collect-title`, `db-template`) also accept a
  wiki name (`enwiktionary`) for its DB in the common location, and exit on a missing file instead of letting
  SQLite create an empty one (`paths.resolve_db()`)

### Fixed

- HTML comments inside template arguments (`{{bor|sq|vec|ruga<!--||id-->}}`) are removed before templates are
  parsed (`templates.uncomment()`); the comment leaked into source terms and etymology chains

## [0.6.1] - 2026-11-30

### Fixed

- `wikt-reach` matches an inflected form by its lemma even when the form has an etymology of its own
  (Russian меня, an inflection of я); `Resolver.lemma(always=True)`

## [0.6.0] - 2026-11-30

### Added

- `wikt-reach -v` shows, for each ✓ term, the entries whose descendant lists led to it
  (`path: ine-pro *gʷih₃wós > gem-pro *kwikwaz > ...`); `Resolver.reach_paths()` returns these paths
- `templates.walk()`: every template with arguments, nested ones included (outer templates with inner ones)

### Changed

- `Resolver.reach()` / `wikt-reach` read only the Descendants and Derived terms sections: links in
  etymologies ({{cog}}, {{m}}) and Related terms no longer count as reached or lead to other roots
- `wikt-reach` marks ✓ terms without an entry `no entry`
- `wikt-reach` marks a one-way link (the term's etymology cites the root, but the root's lists do not reach
  the term) ✓ instead of ✗, still noted `(one-way link)`
- `lua -t` without template arguments exits with an error instead of expanding with an empty frame
  (unless the page calls the template without arguments too)

### Fixed

- `Resolver.reach()` read only the inner template of nested ones (`{{desc|en|quick|qq={{m|en|wick}}}}`)
  and only the first term of a {{desc}} with several (`{{desc|gem-pro|*kwiwaz|*kwikwaz}}`)
- `Resolver.get()` of a reconstruction also retries without macrons and breves (Proto-Slavic *gně̄zdò)
- `wikt-reach` notes drop the `<...>` modifiers of {{etymon}} terms
- `templates.etymons()` (and so `Resolver.ancestors()`, `wikt-reach`) reads the sources nested in
  `<ety:inh<...>>` modifiers; it left a broken term (`*makros<ety:inh>`) and the chain stopped there
- `Resolver.reach()` / `wikt-reach` keep affixes apart from words: `{{desc|en|-son}}` no longer reaches en son
  (`affix_key()`: `norm()` keeping edge hyphens)

## [0.5.0] - 2026-11-30

### Added

- `wikt-reach` command: whether a reconstruction's descendant lists reach given terms (✓/✗), matching inflected
  forms by their lemma and showing, for terms not reached, the root-language terms of their own etymology
- `search-title -l` takes a reconstructed language by name or code (`Proto-Balto-Slavic`, `ine-bsl-pro`)
- `lua -t` without template arguments warns and shows the page's calls of templates that invoke the module

### Changed

- `search-title` ignores modifier letters (ˀ, ʲ, ː, ...) besides the folded ones (ʷ → w, ʰ → h)

### Fixed

- `Resolver.ancestors()` reads {{etymon}} / {{ety}} chains
- `templates.etymons()` no longer reads a colon inside a modifier (`<id:tooth>`) as a language prefix

## [0.4.0] - 2026-11-30

### Added

- `wikt-entry` command: one language's entry of a term on the English Wiktionary (`-e` Etymology only,
  `-s` matching subsections)
- `wikt-cites` command: the entries of one language whose etymology cites a term, with the citing template
  and the relation (inherited, borrowed, derived)
- `docs/research-workflow.md`: researching words interactively with these commands
- `wiktionary.pron`: `ipa_templates()` ({{IPA}} transcriptions and their accent qualifiers), `select_ipa()`
  (choose one by dialect) and `pron_scopes()` (where to look for one etymology's pronunciation)
- `wiktionary.modules`: a shared `Scribunto` instance (`scribunto()`) and `translit()` (Module:<code>-translit)
- `wiktionary.etymology.relation()`: inherited / borrowed / derived from given parent languages
- `wiktionary.page.subsections()`, `wiktionary.etymology.cognates()`, `wiktionary.templates.strip_links()`,
  `wiktionary.templates.etymons()` ({{ety}} / {{etymon}})

### Changed

- `wiktionary.etymology.strip_marks()` is public (was `_strip_marks`)

### Fixed

- `Resolver.get` (and `wikt-entry`) finds reconstructed terms of attested languages: a term with a leading
  `*` is looked up at `Reconstruction:<language>/<term>` as Wiktionary links it (Vulgar Latin `*corem` →
  `Reconstruction:Latin/corem`), so descendants can be followed through such stages; `Languages.title()`
  gives the same title

## [0.3.0] - 2026-11-29

### Added

- `mw.getContentLanguage()` (`mw.language.getContentLanguage()`) in the Lua environment: the wiki's language
  code and case functions (used by Module:cel-verbs, for example)

## [0.2.1] - 2026-11-29

### Added

- `cache` command: `list` the caches with their sizes and whether a DB uses them, `prune` the unused ones
  (old dumps and MediaWiki versions), `clean` all or one wiki's
- `scribunto.module_file()`

### Changed

- Cached Lua modules have escaped file names, valid on Windows and distinct on case-insensitive file
  systems (`Module:IPA` → `!i!p!a.lua`, `Module:R:Bailly` → `!r%3A!bailly.lua`); modules cached by 0.2.0
  under plain names are no longer used (delete `<data>/cache/<wiki>-<date>/lua/` to remove them)
- Cached Lua modules are written and read without newline translation

## [0.2.0] - 2026-11-29

### Added

- `mediawiki-tools --version`, and `mediawiki_tools.__version__` read from the package metadata
- `mediawiki_tools.scribunto`: run wiki Lua modules from the dump with lupa (bundled Lua 5.1, optional
  `lua` extra) in a minimal Scribunto-like environment (`Scribunto.call()`, `Scribunto.invoke()`); modules are
  extracted into `<data>/cache/<wiki>-<date>/lua/` as they are required, and Scribunto's lualib for the dump's
  MediaWiki version is downloaded into `<data>/scribunto/<version>/`
- `lua` command: run a module function, or `{{#invoke:}}` on a page with template arguments (`-t`)
- `paths.scribunto_dir()`

## [0.1.0] - 2026-11-29

The initial import (ce25f8c) is the `python/tools` scripts of
[wiktionary-tools](https://github.com/7shi/wiktionary-tools); the changes below are relative to it.

### Added

- Standalone uv package (`pyproject.toml`, src layout, CC0 `LICENSE`)
- `mediawiki-tools` command with argparse subcommands (`db-make`, `db-template`, `collect-lang`,
  `collect-title`, `search-title`, `mediawiki`), also runnable as `python -m mediawiki_tools`
- Shared data directory (`$MEDIAWIKI_TOOLS_DATA`, otherwise `~/.local/share/mediawiki-tools`) and a
  `Makefile` to download dumps and build DBs there (`make dump-dates` looks up the latest completed dumps)
- `db-make`: French Wiktionary language headings, resolved by parsing `Module:langues/data`
  (`{{langue|xx}}` is implemented in Lua and cannot be expanded)
- `mediawiki_parse.strip()`: wikitext to plain text (drops tables, including those produced by
  template expansion, EasyTimeline content and interlanguage links)
- `mediawiki_parse.split_toplevel()`: split on `|` outside nested `{{...}}` / `[[...]]`
- `mediawiki` CLI: `--raw` (page text as is) and `--strip` (expanded and stripped); template
  expansion is now the default, with a depth limit and a timeout guard
- `mediawiki_tools.wiktionary`: English Wiktionary helpers
  - `page`: `Wiktionary` (page access following redirects) and `section()`
  - `templates`: flat and nested template parsing, argument helpers, etymology template families
  - `langs`: `Languages`, language codes and headings read from `Module:languages` / `Module:etymology languages`
  - `etymology`: etymology sections and `Resolver` (`get`, `lemma`, `ancestors`, `reach`)
- `collect-lang --etymology`: keep only Etymology sections (`<Language>.etymology.txt`)
- `search-title TERM... [-l LANGUAGE]`: title search ignoring diacritics, case, `·` and hyphens
- `wiktionary.etymology`: `etymology_pages(language)` (Etymology sections cached per dump under
  `<data>/cache/<wiki>-<date>/`, built with `collect-lang --etymology` on first use), `ReverseIndex`
  (source term → pages whose etymology cites it) and `Resolver.descendants` (one language's descendants,
  optionally via intermediate languages)
- `wiktionary.templates`: `sources()` for any language and with link templates (`{{m}}`, `{{cog}}`, ...); `kind()`
- `Languages.varieties()`: a language with the etymology-only languages under it
- `collect-lang -o DIR` and `collect_lang.read()` for its output; `paths.cache_dir()` and `paths.dump_name()`
- pytest suite under `tests/`

### Changed

- Scripts renamed to importable module names (`db-make.py` → `db_make.py`, etc.)
- The DB stores the dump path relative to the DB file, so the two can be moved together
- `test.mk` runs from any directory against the current dump
- `html.unescape` replaces the ad-hoc `entity()` helper

### Fixed

- `mediawiki_parse.replace()`: exponential slowdown (effectively a hang) on pages with many
  sibling unresolved templates; it is now a single left-to-right pass with an explicit stack
- Template parameter substitution: nested defaults such as `{{{a|{{{b}}}}}}` resolve fully, and
  defaults containing unexpanded templates are preserved
- Pipes nested inside templates or links no longer break template arguments and link captions
- `db-make`: the `langcode` table was empty for English Wiktionary, because `Module:languages/data2`,
  `data3/x` and `datax` have been renamed to `data/2`, `data/3/x` and `data/exceptional`; both naming
  schemes are now read
